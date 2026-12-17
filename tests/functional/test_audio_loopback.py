"""
test harness for Audio Processor and snapshot
"""
from    pyvisualiser.core.processaudio import AudioProcessor
from    pyvisualiser.endpoints.roon import RoonEndpoint
from    pyvisualiser.core.displaydriver import GraphicsDriver

from    pyvisualiser.core.framecore import ListNext
from    pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot
from    pyvisualiser.core.profile import ProfileManager
from    pyvisualiser.profiles.standard_profiles import *
from    pygame.locals import *   # this pulls down all the K_* constants
import  time
from    events import Events
import  numpy as np
import  platform



EVENTS  =  ( 'Control', 'Audio', 'KeyPress', 'Metadata', 'Screen' )   
# for an api - this needs to have inbuilt events and additional events with a binder


PI_PLATFORM = {"gfx": "pi_kms", "loopback": "loopin", "roon_zone": "pre3"}
MAC_PLATFORM = {"gfx": "gl", "loopback": "BlackHole 2ch", "roon_zone": "MacViz"}


def machine():
    uname = platform.uname()
    if uname.system == "Darwin":
        return MAC_PLATFORM
    elif uname.system == "Linux":
        if "rpi" in uname.release:
            return PI_PLATFORM
        else:
            return MAC_PLATFORM
    else:
        return MAC_PLATFORM

class Mock_Platform:
    """
    Unified platform coordinator.
    Composes audio capture, metadata endpoint, graphics driver, and hardware controls.
    Uses transparent delegation for backward-compatible attribute access.
    """
    def __init__(self, events, hw_platform: dict):
        self.events = events
        self.hw = hw_platform

        # 1. Compose Subsystems Cleanly
        # self.gfx   = GraphicsDriver(events, gfx=hw_platform.get('gfx', 'gl'))
        self.audio = AudioProcessor(events, device=hw_platform.get('loopback', 'BlackHole 2ch'))
        # self.media = RoonEndpoint(events, maxwh=self.gfx.wh, target_name=hw_platform.get('roon_zone', 'MacViz'))
        # self.hw    = HWInterface()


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
        # self.media.metadata_stop()
        # self.gfx.graphics_end()


if __name__ == "__main__":
    events = Events(EVENTS)
    audio_proc = Mock_Platform(events, hw_platform=machine())

    audio_proc.start_capture()
    last_print = time.monotonic()

    try:
        while True:
            if audio_proc.audio.is_audio_available():
                audio_proc.audio.process()

            now = time.monotonic()
            if now - last_print >= 1.0:
                print(audio_proc.get_audio_snapshot())
                last_print = now

            time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    finally:
        audio_proc.stop_capture()

