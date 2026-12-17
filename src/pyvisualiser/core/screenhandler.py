"""
    Audio Visualiser programme based on preDAC recorder
    this is a sandpit environment to create ideas for use on preDAC
    but using pygame as a renderer to test on Mac OS

    This module manages the events and screen changes
"""
from    pyvisualiser.core.processaudio import AudioProcessor
from    pyvisualiser.endpoints.roon import RoonEndpoint
from    pyvisualiser.core.displaydriver import GraphicsDriver

from    pyvisualiser.core.framecore import ListNext
from    pyvisualiser.core.web_control import *
from    pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot
from    pyvisualiser.core.profile import ProfileManager
from    pyvisualiser.profiles.standard_profiles import *
from    pygame.locals import *   # this pulls down all the K_* constants
import  time
import  queue
from    events import Events
import  numpy as np

# from    screens import *


EVENTS  =  ( 'Control', 'Audio', 'KeyPress', 'Metadata', 'Screen' )   
# for an api - this needs to have inbuilt events and additional events with a binder

""" Use this sub class the either stub out or setup the metadata source """
class MetaData(RoonEndpoint):
    pass

""" Mock HW Platform providing display, audio and physical controls """
class HWInterface():
    """ Base class for Hardware Interface """
    def __init__(self):
        self._volume_pc        = 40.0
        self.audio_source     = "Roon"
        self.audio_sample_rate    = "44.1kHz 16bit"
        self.audio_format     = "flac"
        
    @property
    def volume(self, format='percent'):
        if format == 'db':
            return "%.1fdB" % self.volume_db
        else:
            return "%d" % self.volume_pc
        
    @property
    def volume_pc(self):
        #in time a call to the base HW is needed to read the actual volume setting
        return self._volume_pc

    @volume_pc.setter
    def a(self, val):
        if val >= 0 and val <= 100:
            self.volume_pc = int(val)
        else:
            raise ValueError('set.volume_pc > value exceed bounds ', val)        

    @property
    def volume_db(self):
        return 20*np.log10(self.volume_pc)

    @property
    def source(self):
        #in time a call to the base HW is needed to read the actual volume setting
        return self.audio_source
    @property
    def sample_rate(self):
        #in time a call to the base HW is needed to read the actual volume setting
        return self.audio_sample_rate

    @property
    def format(self):
        #in time a call to the base HW is needed to read the actual volume setting
        return self.audio_format    


class Platform:
    """
    Unified platform coordinator.
    Composes audio capture, metadata endpoint, graphics driver, and hardware controls.
    Uses transparent delegation for backward-compatible attribute access.
    """
    def __init__(self, events, hw_platform: dict):
        self.events = events
        self.hw = hw_platform

        # 1. Compose Subsystems Cleanly
        self.gfx   = GraphicsDriver(events, gfx=hw_platform.get('gfx', 'gl'))
        self.audio = AudioProcessor(events, device=hw_platform.get('loopback', 'BlackHole 2ch'))
        self.media = RoonEndpoint(events, maxwh=self.gfx.wh, target_name=hw_platform.get('roon_zone', 'MacViz'))
        self.hw    = HWInterface()


    def __getattr__(self, name):
        # Prevent infinite recursion if core subsystem references are looked up

        if name in ('audio', 'media', 'gfx', 'hw'):
            raise AttributeError(f"'Platform' object has no attribute '{name}'")

        # # Safely search subsystems only if they are present in instance dict
        subsystems = []
        for sub in ('audio', 'media', 'gfx', 'hw'):
            # print("Platform.__getattr__> DEPRECATED looking up attribute:", name)
            val = self.__dict__.get(sub)
            if val is not None:
                subsystems.append(val)

        for subsystem in subsystems:
            if hasattr(subsystem, name):
                return getattr(subsystem, name)

        raise AttributeError(f"'Platform' object has no attribute '{name}'")


    def get_audio_snapshot(self) -> AudioSnapshot:
        """Export an immutable, self-describing telemetry frame."""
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
            
            # --- Dynamic Sample-Rate & Calibration Metadata ---
            sample_rate=getattr(self.audio, 'rate', 44100),
            bin_bandwidth=getattr(self.audio, 'bin_bandwidth', 43.066),
            floor_db=getattr(self.audio, 'floor_db', 72.0),
            dyn_scale=getattr(self.audio, 'dyn_scale', 112.0),
        )


    def get_media_snapshot(self) -> MediaSnapshot:
        """Export an immutable media frame."""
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
    def __init__(self, screens, hw_platform):

        """ Set up the HW platform inc GFS driver, key handling and audio loopback """
        self.events         = Events(EVENTS)
        self.platform       = Platform(self.events, hw_platform)

        """ Setup the event callbacks """
        self.event_handler = EventHandler(self.events, self.platform, self.screenEvents, self.keyEvents)
        self._web_commands = queue.Queue()
        self.web_server = None

        """Set up the screen for inital Mode"""
        self.startScreen    = screens[0].__name__
        self.preScreenSaver = self.startScreen
        self.activeScreen   = self.startScreen

        self.screen_classes = tuple(screens)
        self.screen_index = 0
        self.screens        = {}    # dict for the screen objects

        self.reload_screens()

    def enqueue_web_command(self, command, value=None):
        """Queue a web command for execution on the render thread."""
        self._web_commands.put((command, value))

    def _process_web_commands(self):
        """Apply queued web commands on the main/render thread."""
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
                # Match the physical UP-arrow mapping.
                self.events.Screen('previous_profile')
            elif command == 'previous_profile':
                # Match the physical DOWN-arrow mapping.
                self.events.Screen('next_profile')
            elif command == 'chain_mode':
                self.event_handler.track_rotate = bool(value)
                print("Web control> chain mode", self.event_handler.track_rotate)

    def get_web_state(self):
        """Return a small read-only snapshot for the browser UI."""
        return {
            'screen': str(self.activeScreen),
            'profile': str(getattr(self.active_profile, 'name', 'Unknown')),
            'chain_mode': bool(self.event_handler.track_rotate),
        }

    def reload_screens(self) -> None:
        """Rebuilds screens against the current ProfileManager active profile."""
        self.active_profile = ProfileManager.get_active()

        # Update driver clear color if profile specifies one
        # Safely look up gfx driver without triggering recursive __getattr__
        gfx = getattr(self.platform, 'gfx', None)
        driver = getattr(gfx, 'driver', None) if gfx else None
        
        # Or if gfx_driver is directly on self.platform.__dict__:
        if driver is None:
            driver = self.platform.__dict__.get('gfx_driver')

        if driver is not None and hasattr(driver, 'clear_color'):
            driver.clear_color = self.active_profile.clear_color

        # Re-instantiate each screen class cleanly
        self.screens.clear()
        menuSequence  = []
        for screen_cls in self.screen_classes:
            # Re-running screen_cls(self.platform) triggers resolve_frame_envelope()
            # which pulls the newly active profile's defaults and theme!
            self.screens[screen_cls.__name__] = screen_cls(self.platform)
            menuSequence.append(screen_cls.__name__)
            print(f"[*] Screen loaded -> <{screen_cls.__name__}>")
        
        self.screenmenu = ListNext(menuSequence, self.startScreen)
        # Set active screen instance
        current_cls = self.screen_classes[self.screen_index]
        self.active_screen = self.screens[current_cls.__name__]

    def shift_profile(self, delta: int = 1) -> None:
        """Switch profile and trigger immediate screen refresh."""
        new_prof = ProfileManager.cycle_profile(delta)
        print(f"[*] Profile Switched -> [{new_prof.name}] | Theme: [{new_prof.active_theme_name}]")
        self.reload_screens()
 

    def screenEvents(self, e, option=None):
        if e == 'set':
            self.activeScreen = option
            print("ScreenController.self.events.Control('set',> active screen is ", option)

        elif e == 'next':
            self.baseScreen   = self.screenmenu.next
            self.activeScreen = self.baseScreen
            print("ScreenController.self.events.Control('next',> active screen is ", self.activeScreen)

        elif e == 'previous':
            self.baseScreen   = self.screenmenu.prev
            self.activeScreen = self.baseScreen
            print("ScreenController.self.events.Control('previous',> active screen is ", self.activeScreen)

        elif e == 'previous_profile':
            self.shift_profile(-1)
            print("ScreenController.self.events.Control('previous_profile',> active profile is ", self.active_profile.name)

        elif e == 'next_profile':
            self.shift_profile(+1)
            print("ScreenController.self.events.Control('next_profile',> active profile is ", self.active_profile.name)

        elif e == 'new_track':
            self.full_update  = True  # force everything to be drawn

        elif e == 'exit':
            self.activeScreen = 'exit'

    def keyEvents(self, key):
        from pyvisualiser.core.profile import ProfileManager
        # from pyvisualiser.styles.presets import LUXURY_PROFILE, NEON_PROFILE, MINIMAL_PROFILE

        # controller = ProfileManager.get_controller()
        # print(f"ScreenController.keyEvents> key={key} id(controller)={id(controller)}")

        # Keyboard Render Stage Debugging (1-4)
        if key == K_1: 
            self.platform.compositor.debug_view = None
            print("RenderStage> FULL SCENE")
        elif key == K_2: 
            self.platform.compositor.debug_view = 'bg'
            print("RenderStage> BACKGROUNDS ONLY (Check alpha mask)")
        elif key == K_3: 
            self.platform.compositor.debug_view = 'ui'
            print("RenderStage> UI GEOMETRY ONLY")
        elif key == K_4: 
            self.platform.compositor.debug_view = 'glow'
            print("RenderStage> EXTRACTED GLOW BUFFER")

        # --- HUD Navigation and Adjustment (New) ---
        elif key == K_UP:    controller.select_prev()
        elif key == K_DOWN:  controller.select_next()
        elif key == K_LEFT:  controller.adjust(None, -0.1)
        elif key == K_RIGHT: controller.adjust(None, 0.1)

        # --- Standard Mappings (Using constants for robustness) ---
        elif key == K_q: controller.adjust('intensity', 0.1)
        elif key == K_a: controller.adjust('intensity', -0.1)
        elif key == K_w: controller.adjust('softness', 0.1)
        elif key == K_s: controller.adjust('softness', -0.1)
        elif key == K_e: controller.adjust('energy', 0.1)
        elif key == K_d: controller.adjust('energy', -0.1)
        elif key == K_r: controller.adjust('depth', 0.1)
        elif key == K_f: controller.adjust('depth', -0.1)
        elif key == K_t: controller.adjust('vignette', 0.1)
        elif key == K_g: controller.adjust('vignette', -0.1)
        elif key == K_y: controller.adjust('sharpness', 0.1)
        elif key == K_h: controller.adjust('sharpness', -0.1)
        elif key == K_z: controller.adjust('threshold', 0.1)
        elif key == K_x: controller.adjust('threshold', -0.1)
        elif key == K_c: controller.adjust('warmth', 0.1)
        elif key == K_v: controller.adjust('warmth', -0.1)
        elif key == K_b: controller.adjust('saturation', 0.1)
        elif key == K_n: controller.adjust('saturation', -0.1)
        elif key == K_l: self.platform.toggle_debug_hud()

        elif self.activeScreen in self.screens:
            self.screens[self.activeScreen].handle_key(key)

        else: 
            print("ScreenController.keyEvents: unknown event", key)

    """ Main execution loop """
    
    def run(self):
        self.exit = False
        self.events.Screen('set', self.startScreen)
        self.events.Control('start')
        loop_count = 0
        CRITICAL_LOOPTIME = (1024000/44100)
        print("ScreenController.run> startup configured profiles-> ", ProfileManager.list_profile_names())
        # from web_control import WebControlServer
        self.web_server = WebControlServer(self, host='0.0.0.0', port=8765)
        self.web_server.start()

        # main loop
        while(self.activeScreen != 'exit'):
            self.events.Control('check_keys')
            self._process_web_commands()


            
            if self.activeScreen != 'exit':  

                # 1. Drain all pending audio frames from the queue (non-blocking)
                #    If there's multiple chunks, process them to catch up.
                audio_processed_ms = 0.0
                start_audio = time.perf_counter()
                
                # is_audio_available() grabs one chunk off the queue and updates mono/left/right structures
                # Because audio buffer comes in chunks like 2048 at 44.1kHz (21 FPS),
                # we only want to process what has arrived, but draw regardless to preserve smooth 60fps UI decay
                did_audio_update = False
                while self.platform.is_audio_available():
                    self.platform.process() 
                    self.platform.data_available = False # Reset the flag
                    self.audioready = 0
                    did_audio_update = True

                # Make this event driven so it does not hammer performance
                audio = self.platform.get_audio_snapshot()
                media = self.platform.get_media_snapshot()    
                    
                processing_time_ms = (time.perf_counter() - start_audio) * 1000

                # 2. Draw and Render the Frame
                start_draw = time.perf_counter()
                
                # build and update the display
                screen = self.screens[self.activeScreen]
                title = "Profile -> [ "+self.active_profile.name +" ] : "+screen.title + " > " + type(screen).__name__ if hasattr(screen, 'title') else type(screen).__name__
                self.events.Control('loop_start', text=title)

                # Reset compositor passes for this frame
                if hasattr(self.platform, 'compositor'):
                    self.platform.compositor.clear_passes()
                    # Re-add GeometryPass as UI pass
                    self.platform.compositor.add_ui_pass(self.platform.gfx_driver.geometry_pass)

                screen.update_screen(audio=audio, media=media)
                drawing_time_ms = (time.perf_counter() - start_draw) * 1000

                # 2. Draw and Render the Frame
                # start_draw = time.perf_counter()
                
                # # build and update the display
                # screen = self.screens[self.activeScreen]
                # title = screen.title + " > " + type(screen).__name__ if hasattr(screen, 'title') else type(screen).__name__
                # self.events.Control('loop_start', text=title)

                self.events.Control('loop_end')
                render_time_ms = ((time.perf_counter() - start_draw) * 1000) - drawing_time_ms
                
                # 3. Rest to maintain target lock FPS (e.g 60Hz)
                self.platform.regulate_fps()
                self.full_update = False  # Only draw what has changed

                # 4. Telemetry
                if loop_count % self.platform.FPS == 0:
                    loop_time = processing_time_ms + drawing_time_ms + render_time_ms
                    
                    if loop_time > CRITICAL_LOOPTIME: 
                        print("Controller.run> **WARNING** loop time %.2fms exceeds capture time %.2fms, audio %.2fms, draw %.2fms, render %.2fms, %.2ffps, %.2f%%" % 
                              (loop_time, CRITICAL_LOOPTIME, processing_time_ms, drawing_time_ms, render_time_ms, self.platform.clock.get_fps(), self.platform.area_drawn()) )
                    elif self.platform.clock.get_fps() < self.platform.FPS * 0.9:
                        print("Controller.run> loop time: %.2fms, audio %.2fms, draw %.2fms, render %.2fms, %.2ffps, %.1f%%" % 
                              (loop_time, processing_time_ms, drawing_time_ms, render_time_ms, self.platform.clock.get_fps(), self.platform.area_drawn()) )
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
    
 
""" Event processing - this is configured according to the platform/enviroment"""
class EventHandler:        
    def __init__(self, events, platform, screen_handler,key_handler=None):

        self.platform          = platform
        self.track_rotate      = False
        """ Setup the event callbacks """
        self.events            = events
        self.events.KeyPress  += self.KeyAction        # when the remote controller is pressed
        self.events.Audio     += self.AudioAction      # respond to a new sample, or audio silence
        self.events.Metadata  += self.MetadataAction   # respond to a changes to meta data
        self.events.Control   += self.ControlAction    # respond controls, start, stop, check, end loop 
        self.events.Screen    += screen_handler        # change screens
        self.key_handler       = key_handler


    def ControlAction(self, e, text=None):
        if e == 'start':
            self.platform.start_capture()

        elif e =='exit':
            self.platform.stop()

        elif e == 'check_keys':
            self.platform.checkKeys()

        elif e == 'loop_start':
            self.platform.draw_start(text)

        elif e == 'loop_end':
            self.platform.draw_end()

        else:
            print("EventHandler.ControlAction> unknown event ",e)


    def AudioAction(self, e):
        if e == 'capture':
            # print("EventHandler.AudioAction> %d sample buffer underrun, dump old data " % self.audioready)
            self.platform.process()
        elif e in ('signal_detected', 'silence_detected'):
            pass

        else:
            print("EventHandler.AudioAction> unprocessed event ",e)

    def KeyAction(self, key):
        if key == K_SPACE:
            print("EventHandler.KeyAction> Exiting....")
            self.events.Screen('exit')

        elif key == K_LEFT:
            if getattr(self.platform, 'show_debug_hud', False):
                # Pass to HUD adjustment
                if self.key_handler: self.key_handler(key)
            else:
                self.platform.clear_screen()
                self.events.Screen('previous')

        elif key == K_RIGHT:
            if getattr(self.platform, 'show_debug_hud', False):
                # Pass to HUD adjustment
                if self.key_handler: self.key_handler(key)
            else:
                self.platform.clear_screen()
                self.events.Screen('next')

        elif key == 114:  #R key pressed
            self.track_rotate = not self.track_rotate
            print("EventHandler.KeyAction> R: track screen rotate", self.track_rotate)

        elif key == K_UP:
            self.events.Screen('previous_profile')
            print("EventHandler.KeyAction> UP: profile change up")

        elif key == K_DOWN:
            self.events.Screen('next_profile')
            print("EventHandler.KeyAction> DOWN: profile change down")

        elif key == 'exit':
            print("EventHandler.KeyAction> quit")
            self.events.Screen('exit')
        else:
            # Pass other keys to the screen controller (and thus the active screen)
            if self.key_handler:
                self.key_handler(key)
            else:
                print("EventHandler.KeyAction> unknown event ",key)
        

    def MetadataAction(self, key):
        # print("EventHandler.MetadataAction> event ", key)
        if key == 'start':
            print("EventHandler.MetadataAction> track started")

        elif key == 'new_track':
            print("EventHandler.MetadataAction> new track - pop up display ", key)
            self.events.Screen('new_track')
            if self.track_rotate: self.events.Screen('next')

        elif key == 'stop':
            print("EventHandler.MetadataAction> track stopped - display nothing new")

        elif key =='trackNotified':
            print("EventHandler.MetadataAction> track notification timeout")

        else:
            print("EventHandler.MetadataAction> unknown event ", key)

       