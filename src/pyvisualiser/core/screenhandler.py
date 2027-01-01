"""
Audio Visualiser Screen and Platform Coordinator
Manages event distribution, screen lifecycles, profile switching,
hardware thermal governance, performance telemetry, and lazy screen caching.

v1.0 baloothebear4 Dec 2023   Original mockups
v2.0 baloothebear4 Feb 2026   ModernGL integration
v2.4 baloothebear4 Dec 2026   Instant Lazy Profile Switching & Fork-Free Telemetry
"""
import sys
import os
import time
import select
import queue
import threading
import numpy as np
from events import Events
from pygame.locals import *

from pyvisualiser.core.processaudio import AudioProcessor
from pyvisualiser.endpoints.roon import RoonEndpoint
from pyvisualiser.core.displaydriver import GraphicsDriver
from pyvisualiser.core.telemetry import TelemetryEngine
from pyvisualiser.core.framecore import ListNext
from pyvisualiser.core.web_control import WebControlServer
from pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot
from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.profiles.standard_profiles import *

try:
    from pyvisualiser.screens.screensaver import ScreenSaver
except ImportError:
    try:
        from pyvisualiser.screens import ScreenSaver
    except ImportError:
        ScreenSaver = None

EVENTS = ('Control', 'Audio', 'KeyPress', 'Metadata', 'Screen')


class MetaData(RoonEndpoint):
    pass


class HWInterface:
    def __init__(self):
        self._volume_pc = 40.0
        self.audio_source = "Roon"
        self.audio_sample_rate = "44.1kHz 16bit"
        self.audio_format = "flac"

    @property
    def volume(self, format='percent'):
        if format == 'db':
            return "%.1fdB" % self.volume_db
        else:
            return "%d" % self.volume_pc

    @property
    def volume_pc(self):
        return self._volume_pc

    @volume_pc.setter
    def volume_pc(self, val):
        if 0 <= val <= 100:
            self._volume_pc = int(val)
        else:
            raise ValueError('set.volume_pc > value exceed bounds ', val)

    @property
    def volume_db(self):
        return 20 * np.log10(max(1.0, self.volume_pc))

    @property
    def source(self):
        return self.audio_source

    @property
    def sample_rate(self):
        return self.audio_sample_rate

    @property
    def format(self):
        return self.audio_format


class Platform:
    def __init__(self, events, hw_platform: dict):
        self.events = events
        self.hw_config = hw_platform

        self.gfx = GraphicsDriver(events, gfx=hw_platform.get('gfx', 'gl'))
        self.audio = AudioProcessor(events, device=hw_platform.get('loopback', 'BlackHole 2ch'))
        self.media = RoonEndpoint(events, maxwh=self.gfx.wh, target_name=hw_platform.get('roon_zone', 'MacViz'))
        self.hw = HWInterface()

    def __getattr__(self, name):
        if name in ('audio', 'media', 'gfx', 'hw'):
            raise AttributeError(f"'Platform' object has no attribute '{name}'")

        subsystems = []
        for sub in ('audio', 'media', 'gfx', 'hw'):
            val = self.__dict__.get(sub)
            if val is not None:
                subsystems.append(val)

        for subsystem in subsystems:
            if hasattr(subsystem, name):
                return getattr(subsystem, name)

        raise AttributeError(f"'Platform' object has no attribute '{name}'")

    def get_audio_snapshot(self) -> AudioSnapshot:
        if hasattr(self.audio, 'get_analysis'):
            analysis_dict = self.audio.get_analysis() or {}
        elif hasattr(self.audio, 'analysis') and isinstance(self.audio.analysis, dict):
            analysis_dict = self.audio.analysis.copy()
        else:
            analysis_dict = {}

        return AudioSnapshot(
            vu=self.audio.vu.copy() if hasattr(self.audio, 'vu') else {},
            analysis=analysis_dict,
            peaks=self.audio.peak.copy() if hasattr(self.audio, 'peak') else {},
            bins=self.audio.bins.copy() if hasattr(self.audio, 'bins') else {},
            samples=self.audio.samples.copy() if hasattr(self.audio, 'samples') else {},
            bass=getattr(self.audio, 'bass', 0.0),
            treble=getattr(self.audio, 'treble', 0.0),
            bpm=getattr(self.audio, 'bpm', 0.0),
            is_beat='beat' in getattr(self.audio, 'trigger_detected', []),
            is_silent=getattr(self.audio, 'is_silent', False),
            sample_rate=getattr(self.audio, 'rate', 44100),
            bin_bandwidth=getattr(self.audio, 'bin_bandwidth', 43.066),
            floor_db=getattr(self.audio, 'floor_db', 72.0),
            dyn_scale=getattr(self.audio, 'dyn_scale', 112.0),
        )

    def get_media_snapshot(self) -> MediaSnapshot:
        return MediaSnapshot(
            track=self.media.track,
            artist=self.media.artist,
            album=self.media.album,
            duration=self.media.duration,
            elapsed=self.media.elapsed,
            volume=self.hw.volume,
            volume_db=self.hw.volume_db,
            source=self.hw.source,
            format=self.hw.format,
            sample_rate=self.hw.sample_rate,
            playing=self.media.playing,
            album_art=self.media.album_art,
            artist_art=self.media.artist_art,
        )

    def start_capture(self):
        self.audio.start_capture()

    def stop_capture(self):
        self.audio.stop_capture()

    def stop(self):
        print("Platform.stop> shutting down...")
        self.audio.stop_capture()
        self.media.metadata_stop()
        self.gfx.graphics_end()


class ScreenController:
    """
    Master runtime coordinator.
    Instant-boot and zero-lag profile switching via lazy on-demand screen compilation.
    """
    def __init__(self, screens=None, hw_platform=None):
        self.events = Events(EVENTS)
        self.hw_platform = hw_platform or {}
        self.platform = Platform(self.events, self.hw_platform)
        self.telemetry = TelemetryEngine()

        self._explicit_screens = tuple(screens) if (screens is not None and len(screens) > 0) else None

        # Metadata callbacks may arrive on a Roon worker thread while the first
        # screen (or a replacement profile screen) is still being constructed.
        # Queue screen events until the controller's navigation state is ready.
        self._screens_ready = False
        self._pending_screen_events = queue.Queue()
        self._screen_events_lock = threading.RLock()

        self.event_handler = EventHandler(self.events, self.platform, self.screenEvents, self.keyEvents)
        self._web_commands = queue.Queue()
        self.web_server = None

        self.screen_classes = ()
        self.screens = {}
        self.startScreen = ""
        self.activeScreen = ""
        self.active_screen = None

        # Automation Modes
        self.profile_chain = False

        # Modal Temporary Screen Stack
        self.temporary_screen = None
        self.pre_temporary_screen = None

        # Thermal Governor State
        self.thermal_tier = 0
        self.effective_fps = 60
        self._last_thermal_check = 0.0

        self.reload_screens()

    def _resolve_screen_classes(self) -> tuple:
        classes = []

        if self._explicit_screens is not None:
            classes = list(self._explicit_screens)
        else:
            prof_name = self.active_profile.name
            override = ProfileManager.get_screens_override(prof_name)
            if override:
                classes = list(override)
            elif self.active_profile.screens:
                classes = list(self.active_profile.screens)
            else:
                try:
                    from pyvisualiser.screens.archetypes import Arch1
                    classes = [Arch1]
                except Exception:
                    try:
                        from tests.suite.test_archetypes import Arch1
                        classes = [Arch1]
                    except Exception:
                        classes = []

        if ScreenSaver is not None and ScreenSaver not in classes:
            classes.append(ScreenSaver)

        return tuple(classes)

    def reload_screens(self) -> None:
        """Instant profile reload: clears screen cache and builds only the active screen."""
        with self._screen_events_lock:
            self._screens_ready = False

        self.active_profile = ProfileManager.get_active()

        # Update driver clear color
        gfx = getattr(self.platform, 'gfx', None)
        driver = getattr(gfx, 'driver', None) if gfx else None
        if driver is None:
            driver = self.platform.__dict__.get('gfx_driver')

        if driver is not None and hasattr(driver, 'clear_color'):
            driver.clear_color = self.active_profile.clear_color

        self.screen_classes = self._resolve_screen_classes()
        if not self.screen_classes:
            print("ScreenController.WARNING> No screens available to load.")
            return

        # Clear cached screens cleanly without destroying shared driver resources
        self.screens.clear()

        # Determine target screen name
        all_names = [cls.__name__ for cls in self.screen_classes]
        menu_names = [name for name in all_names if name != 'ScreenSaver']
        if not menu_names:
            menu_names = all_names

        target_name = self.activeScreen if self.activeScreen in all_names else menu_names[0]

        # Establish navigation state BEFORE constructing a screen. Screen
        # constructors can indirectly trigger metadata callbacks.
        self.screenmenu = ListNext(menu_names, target_name)

        # Instant compilation: instantiate ONLY the active screen (25ms)
        target_cls = next(cls for cls in self.screen_classes if cls.__name__ == target_name)
        t0 = time.perf_counter()
        active_inst = target_cls(self.platform)
        load_ms = (time.perf_counter() - t0) * 1000

        self.screens[target_name] = active_inst
        self.startScreen = target_name
        self.activeScreen = target_name
        self.active_screen = active_inst

        print(f"[*] Active Screen Loaded -> <{target_name}> ({load_ms:.1f}ms) under Profile [{self.active_profile.name}]")

        # Release deferred callbacks only after the active screen, cache and
        # navigation menu are all consistent. Hold the re-entrant lock while
        # draining so callbacks from other threads cannot overtake queued ones.
        with self._screen_events_lock:
            self._screens_ready = True
            while True:
                try:
                    event, option = self._pending_screen_events.get_nowait()
                except queue.Empty:
                    break
                self._dispatch_screen_event(event, option)

    def _get_or_build_screen(self, screen_name: str):
        """Lazy on-demand screen loader: builds and caches on first navigation."""
        if screen_name in self.screens:
            return self.screens[screen_name]

        for screen_cls in self.screen_classes:
            if screen_cls.__name__ == screen_name:
                t0 = time.perf_counter()
                instance = screen_cls(self.platform)
                load_ms = (time.perf_counter() - t0) * 1000
                self.screens[screen_name] = instance
                print(f"[*] On-demand screen built -> <{screen_name}> ({load_ms:.1f}ms)")
                return instance
        return None

    def push_temporary_screen(self, screen_name: str) -> bool:
        if self.temporary_screen == screen_name:
            return True

        print(f"ScreenController> Pushing temporary modal screen: [{screen_name}]")
        self.pre_temporary_screen = self.activeScreen
        target = self._get_or_build_screen(screen_name)
        if target:
            self.temporary_screen = screen_name
            self.activeScreen = screen_name
            self.active_screen = target
            return True

        return False

    def pop_temporary_screen(self) -> None:
        if self.temporary_screen is None:
            return

        print(f"ScreenController> Popping temporary screen, restoring [{self.pre_temporary_screen}]")
        restore_name = self.pre_temporary_screen or self.startScreen
        self.temporary_screen = None
        self.pre_temporary_screen = None
        self.activeScreen = restore_name
        self.active_screen = self._get_or_build_screen(restore_name)

    def advance_profile_chain(self) -> None:
        menu_names = [cls.__name__ for cls in self.screen_classes if cls.__name__ != 'ScreenSaver']
        if not menu_names:
            menu_names = [cls.__name__ for cls in self.screen_classes]

        try:
            curr_idx = menu_names.index(self.activeScreen)
        except ValueError:
            curr_idx = 0

        if curr_idx + 1 < len(menu_names):
            next_name = menu_names[curr_idx + 1]
            self.events.Screen('set', next_name)
        else:
            print("[*] Profile Chain: completed screens for profile, advancing to next profile...")
            self.shift_profile(+1)

    def shift_profile(self, delta: int = 1) -> None:
        new_prof = ProfileManager.cycle_profile(delta)
        print(f"[*] Profile Switched -> [{new_prof.name}] | Theme: [{new_prof.active_theme_name}]")
        self.reload_screens()

    def enqueue_web_command(self, command, value=None):
        self._web_commands.put((command, value))

    def _process_web_commands(self):
        while True:
            try:
                command, value = self._web_commands.get_nowait()
            except queue.Empty:
                break

            if command == 'next':
                self.platform.clear_screen()
                self.events.Screen('next')
            elif command == 'previous':
                self.platform.clear_screen()
                self.events.Screen('previous')
            elif command == 'next_profile':
                self.events.Screen('previous_profile')
            elif command == 'previous_profile':
                self.events.Screen('next_profile')
            elif command == 'chain_mode':
                self.event_handler.track_rotate = bool(value)
                print("Web control> chain mode", self.event_handler.track_rotate)
            elif command == 'profile_chain':
                self.profile_chain = bool(value)
                self.event_handler.profile_chain = self.profile_chain
                print("Web control> profile chain mode", self.profile_chain)

    def get_web_state(self):
        metrics = self.telemetry.get_metrics()
        metrics["thermal_tier"] = self.thermal_tier
        metrics["effective_fps"] = self.effective_fps
        return {
            'screen': str(self.activeScreen),
            'profile': str(getattr(self.active_profile, 'name', 'Unknown')),
            'chain_mode': bool(self.event_handler.track_rotate),
            'profile_chain': bool(self.profile_chain),
            'telemetry': metrics,
        }

    def screenEvents(self, e, option=None):
        """Serialize screen events and defer them during screen construction."""
        with self._screen_events_lock:
            if not self._screens_ready:
                self._pending_screen_events.put((e, option))
                return
            self._dispatch_screen_event(e, option)

    def _dispatch_screen_event(self, e, option=None):
        if e == 'set':
            self.activeScreen = option
            self.active_screen = self._get_or_build_screen(self.activeScreen)
        elif e == 'next':
            if self.profile_chain:
                self.advance_profile_chain()
            else:
                self.baseScreen = self.screenmenu.next
                self.activeScreen = self.baseScreen
                self.active_screen = self._get_or_build_screen(self.activeScreen)
        elif e == 'previous':
            self.baseScreen = self.screenmenu.prev
            self.activeScreen = self.baseScreen
            self.active_screen = self._get_or_build_screen(self.activeScreen)
        elif e == 'previous_profile':
            self.shift_profile(-1)
        elif e == 'next_profile':
            self.shift_profile(+1)
        elif e == 'new_track':
            self.full_update = True
        elif e == 'exit':
            self.activeScreen = 'exit'

    def keyEvents(self, key):
        if key == K_1:
            self.platform.compositor.debug_view = None
            print("RenderStage> FULL SCENE")
        elif key == K_2:
            self.platform.compositor.debug_view = 'bg'
            print("RenderStage> BACKGROUNDS ONLY")
        elif key == K_3:
            self.platform.compositor.debug_view = 'ui'
            print("RenderStage> UI GEOMETRY ONLY")
        elif key == K_4:
            self.platform.compositor.debug_view = 'glow'
            print("RenderStage> EXTRACTED GLOW BUFFER")
        elif key in (K_d, ord('d'), ord('D'), 'd', 'D'):
            self.telemetry.print_console_report()
        elif key in (ord('p'), ord('P')):
            self.profile_chain = not self.profile_chain
            self.event_handler.profile_chain = self.profile_chain
            print("[*] Profile Chain Mode toggled:", self.profile_chain)
        elif self.active_screen:
            self.active_screen.handle_key(key)
        else:
            print("ScreenController.keyEvents: unknown event", key)

    def _poll_stdin_nonblocking(self):
        try:
            if not sys.stdin.isatty():
                return
            r, _, _ = select.select([sys.stdin], [], [], 0.0)
            if r:
                char = sys.stdin.read(1)
                if char in ('d', 'D'):
                    self.telemetry.print_console_report()
                elif char in ('p', 'P'):
                    self.profile_chain = not self.profile_chain
                    self.event_handler.profile_chain = self.profile_chain
                    print("[*] Profile Chain Mode toggled via SSH:", self.profile_chain)
                elif char == ' ':
                    print("\nConsole> Exiting via SSH spacebar...")
                    self.events.Screen('exit')
        except Exception:
            pass

    def _update_thermal_governor(self, now: float):
        if now - self._last_thermal_check < 2.0:
            return

        self._last_thermal_check = now
        temp_c = self.telemetry.get_temperature()
        if temp_c <= 0.0:
            return

        base_fps = max(10, int(getattr(self.active_profile, 'fps_limit', 60) or 60))

        if temp_c >= 80.0:
            if self.thermal_tier != 3:
                print(f"\n[!] ThermalGovernor: CRITICAL ({temp_c:.1f}°C) - Throttling to 20 FPS.")
                self.thermal_tier = 3
            self.effective_fps = 20
        elif temp_c >= 74.0:
            if self.thermal_tier < 2:
                print(f"\n[!] ThermalGovernor: HOT ({temp_c:.1f}°C) - Latching to 30 FPS to cool SoC.")
                self.thermal_tier = 2
            self.effective_fps = 30
        elif temp_c <= 66.0 and self.thermal_tier > 0:
            print(f"\n[*] ThermalGovernor: NOMINAL ({temp_c:.1f}°C) - Restoring {base_fps} FPS.")
            self.thermal_tier = 0
            self.effective_fps = base_fps
        elif self.thermal_tier == 0:
            self.effective_fps = base_fps

    def run(self):
        self.exit = False
        self.events.Screen('set', self.startScreen)
        self.events.Control('start')
        loop_count = 0
        CRITICAL_LOOPTIME = (1024000 / 44100)
        print("ScreenController.run> startup configured profiles-> ", ProfileManager.list_profile_names())

        self.web_server = WebControlServer(self, host='0.0.0.0', port=8765)
        self.web_server.start()

        while self.activeScreen != 'exit':
            self.events.Control('check_keys')
            self._poll_stdin_nonblocking()
            self._process_web_commands()

            if self.activeScreen != 'exit':
                now = time.perf_counter()
                self._update_thermal_governor(now)

                start_audio = time.perf_counter()
                while self.platform.is_audio_available():
                    self.platform.process()
                    self.platform.data_available = False
                    self.audioready = 0

                audio = self.platform.get_audio_snapshot()
                media = self.platform.get_media_snapshot()
                processing_time_ms = (time.perf_counter() - start_audio) * 1000

                # Silence-driven Modal Temporary Screen management
                if audio.is_silent:
                    self.push_temporary_screen('ScreenSaver')
                elif self.temporary_screen == 'ScreenSaver':
                    self.pop_temporary_screen()

                start_draw = time.perf_counter()
                screen = self.active_screen or self._get_or_build_screen(self.activeScreen)
                title = f"Profile -> [ {self.active_profile.name} ] : {screen.title} > {type(screen).__name__}" if hasattr(screen, 'title') else type(screen).__name__
                self.events.Control('loop_start', text=title)

                if hasattr(self.platform, 'compositor'):
                    self.platform.compositor.clear_passes()
                    self.platform.compositor.add_ui_pass(self.platform.gfx_driver.geometry_pass)

                screen.update_screen(audio=audio, media=media)
                drawing_time_ms = (time.perf_counter() - start_draw) * 1000

                self.events.Control('loop_end')
                render_time_ms = ((time.perf_counter() - start_draw) * 1000) - drawing_time_ms

                self.platform.clock.tick(self.effective_fps)
                self.full_update = False

                self.telemetry.record_frame(
                    audio_ms=processing_time_ms,
                    draw_ms=drawing_time_ms,
                    render_ms=render_time_ms,
                    target_fps=float(self.effective_fps),
                    current_fps=float(self.platform.clock.get_fps() or self.effective_fps)
                )

                if loop_count % max(1, self.effective_fps) == 0:
                    loop_time = processing_time_ms + drawing_time_ms + render_time_ms
                    if loop_time > CRITICAL_LOOPTIME and self.thermal_tier == 0:
                        print("Controller.run> **WARNING** loop time %.2fms exceeds capture time %.2fms, audio %.2fms, draw %.2fms, render %.2fms, %.2ffps" %
                              (loop_time, CRITICAL_LOOPTIME, processing_time_ms, drawing_time_ms, render_time_ms, self.platform.clock.get_fps()))
                    loop_count = 0
                loop_count += 1

        self.events.Control('exit')
        if self.web_server is not None:
            self.web_server.stop()

    def stop(self):
        if self.web_server is not None:
            self.web_server.stop()
            self.web_server = None
        self.platform.stop()


class EventHandler:
    def __init__(self, events, platform, screen_handler, key_handler=None):
        self.platform = platform
        self.track_rotate = True
        self.profile_chain = False
        self.events = events
        self.events.KeyPress += self.KeyAction
        self.events.Audio += self.AudioAction
        self.events.Metadata += self.MetadataAction
        self.events.Control += self.ControlAction
        self.events.Screen += screen_handler
        self.key_handler = key_handler

    def ControlAction(self, e, text=None):
        if e == 'start':
            self.platform.start_capture()
        elif e == 'exit':
            self.platform.stop()
        elif e == 'check_keys':
            self.platform.checkKeys()
        elif e == 'loop_start':
            self.platform.draw_start(text)
        elif e == 'loop_end':
            self.platform.draw_end()
        else:
            print("EventHandler.ControlAction> unknown event ", e)

    def AudioAction(self, e):
        if e == 'capture':
            self.platform.process()
        elif e in ('signal_detected', 'silence_detected'):
            pass
        else:
            print("EventHandler.AudioAction> unprocessed event ", e)

    def KeyAction(self, key):
        if key == K_SPACE:
            print("EventHandler.KeyAction> Exiting....")
            self.events.Screen('exit')
        elif key == K_LEFT:
            self.platform.clear_screen()
            self.events.Screen('previous')
        elif key == K_RIGHT:
            self.platform.clear_screen()
            self.events.Screen('next')
        elif key in (114, ord('r'), ord('R')):
            self.track_rotate = not self.track_rotate
            print("EventHandler.KeyAction> R: track screen rotate", self.track_rotate)
        elif key == K_UP:
            self.events.Screen('previous_profile')
            print("EventHandler.KeyAction> UP: profile change up")
        elif key == K_DOWN:
            self.events.Screen('next_profile')
            print("EventHandler.KeyAction> DOWN: profile change down")
        elif key in (K_d, ord('d'), ord('D'), 'd', 'D', ord('p'), ord('P')):
            if self.key_handler:
                self.key_handler(key)
        elif key == 'exit':
            print("EventHandler.KeyAction> quit")
            self.events.Screen('exit')
        else:
            if self.key_handler:
                self.key_handler(key)
            else:
                print("EventHandler.KeyAction> unknown event ", key)

    def MetadataAction(self, key):
        if key == 'start':
            print("EventHandler.MetadataAction> track started")
        elif key == 'new_track':
            print("EventHandler.MetadataAction> new track - pop up display ", key)
            self.events.Screen('new_track')
            if self.profile_chain or self.track_rotate:
                self.events.Screen('next')
        elif key == 'stop':
            print("EventHandler.MetadataAction> track stopped")
        elif key == 'trackNotified':
            print("EventHandler.MetadataAction> track notification timeout")
        else:
            print("EventHandler.MetadataAction> unknown event ", key)
