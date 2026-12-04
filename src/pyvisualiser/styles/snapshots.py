# In src/pyvisualiser/styles/state.py

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
import numpy as np

from pyvisualiser.styles.base_defs import Channel


# In src/pyvisualiser/styles/state.py (inside AudioSnapshot)

@dataclass(frozen=True)
class AudioSnapshot:
    """Immutable audio telemetry payload pumped once per render tick."""
    vu: Dict[str, float] = field(default_factory=dict)
    peaks: Dict[str, float] = field(default_factory=dict)
    bins: Union[Dict[str, Any], List[float], np.ndarray] = field(default_factory=dict)
    samples: Dict[str, np.ndarray] = field(default_factory=dict)
    bass: float = 0.0
    treble: float = 0.0
    bpm: float = 0.0
    is_beat: bool = False
    analysis: Dict[str, Union[float, bool]] = field(default_factory=dict)

    # Telemetry calibration metadata (dynamic across sample rates)
    sample_rate: int = 44100
    bin_bandwidth: float = 43.066
    floor_db: float = 72.0
    dyn_scale: float = 112.0

    # def get_vu(self, channel: Union[Channel, str] = Channel.MONO) -> float:
    #     """Safe retrieval of VU level by enum or string."""
    #     if not self.vu:
    #         return 0.0
    #     key = channel.value if hasattr(channel, 'value') else str(channel).lower()
    #     val = self.vu.get(channel, self.vu.get(key, self.vu.get('mono', None)))
    #     if val is None and self.vu:
    #         val = next(iter(self.vu.values()))
    #     return float(val) if val is not None else 0.0

    def get_peak(self, channel: Union[Channel, str] = Channel.MONO) -> float:
        """Safe retrieval of peak level by enum or string."""
        if not self.peaks:
            return 0.0
        key = channel.value if hasattr(channel, 'value') else str(channel).lower()
        val = self.peaks.get(channel, self.peaks.get(key, self.peaks.get('mono', None)))
        if val is None and self.peaks:
            val = next(iter(self.peaks.values()))
        return float(val) if val is not None else 0.0

    def get_samples(self, channel: Union[Channel, str] = Channel.MONO) -> Optional[np.ndarray]:
        """Safe retrieval of raw PCM samples array."""
        if not self.samples:
            return None
        key = channel.value if hasattr(channel, 'value') else str(channel).lower()
        val = self.samples.get(channel, self.samples.get(key, self.samples.get('mono', None)))
        if val is None and self.samples:
            val = next(iter(self.samples.values()))
        return val

    # def get_bins(self, channel: Union[Channel, str] = Channel.MONO) -> np.ndarray:
    #     """Safe retrieval of 1D FFT frequency bins array for the given channel."""
    #     if not self.bins:
    #         return np.array([], dtype=np.float32)

    #     # If bins is a channel dictionary: {'left': array, 'right': array}
    #     if isinstance(self.bins, dict):
    #         key = channel.value if hasattr(channel, 'value') else str(channel).lower()
    #         raw = self.bins.get(channel, self.bins.get(key, self.bins.get('mono', None)))
    #         if raw is None and self.bins:
    #             raw = next(iter(self.bins.values()))
    #         if raw is not None:
    #             return np.asarray(raw, dtype=np.float32)
    #         return np.array([], dtype=np.float32)

    #     # Flat array or list fallback
    #     return np.asarray(self.bins, dtype=np.float32)

    # def pack_fft(
    #     self,
    #     intervalUpperF: List[float],
    #     channel: Union[Channel, str] = Channel.MONO,
    #     bin_bandwidth: float = 43.066,   # RATE / (FRAME + NUMPADS) e.g. 44100 / 1024
    #     floor_db: float = 72.0,          # -minC from AudioProcessor
    #     dyn_scale: float = 112.0,        # peakC + floor from AudioProcessor
    # ) -> List[float]:
    #     """
    #     Packs continuous FFT bins into octave intervals and converts amplitudes into
    #     calibrated decibel percentages [0.0, 1.0]. Matches AudioProcessor.packFFT.
    #     """
    #     raw_bins = self.get_bins(channel)
    #     if len(raw_bins) <= 1:
    #         return [0.0] * len(intervalUpperF)

    #     startbin = 1  # Ignore bin 0 (DC offset)
    #     spectrumBands = []
    #     num_raw_bins = len(raw_bins)

    #     for band in intervalUpperF:
    #         bincount = startbin

    #         while bincount * bin_bandwidth <= band and bincount < num_raw_bins:
    #             bincount += 1

    #         # Extract slice of bins for this octave band
    #         band_slice = raw_bins[startbin:bincount]
    #         if len(band_slice) > 0:
    #             mean_val = float(np.mean(band_slice))
    #         else:
    #             mean_val = float(raw_bins[min(startbin, num_raw_bins - 1)])

    #         # Convert to decibels (log10)
    #         level = 20.0 * np.log10(mean_val + 1e-7)

    #         # Normalise dB to [0.0, 1.0] percentage
    #         pc = (floor_db + level) / dyn_scale
    #         spectrumBands.append(max(0.0, min(1.0, pc)))

    #         startbin = bincount

    #     return spectrumBands

# In src/pyvisualiser/styles/state.py

# @dataclass(frozen=True)
# class AudioSnapshot:
#     """Immutable audio telemetry payload pumped once per render tick."""
#     vu: Dict[str, float] = field(default_factory=dict)
#     peaks: Dict[str, float] = field(default_factory=dict)
#     bins: Union[Dict[str, Any], List[float], np.ndarray] = field(default_factory=dict)
#     samples: Dict[str, np.ndarray] = field(default_factory=dict)
#     bass: float = 0.0
#     treble: float = 0.0
#     bpm: float = 0.0
#     is_beat: bool = False
#     analysis: Dict[str, Union[float, bool]] = field(default_factory=dict)



    def get_vu(self, channel: Union[Channel, str] = Channel.MONO) -> float:
        if not self.vu:
            return 0.0
        key = channel.value if hasattr(channel, 'value') else str(channel).lower()
        val = self.vu.get(channel, self.vu.get(key, self.vu.get('mono', None)))
        if val is None and self.vu:
            val = next(iter(self.vu.values()))
        return float(val) if val is not None else 0.0

    def get_bins(self, channel: Union[Channel, str] = Channel.MONO) -> np.ndarray:
        if not self.bins:
            return np.array([], dtype=np.float32)

        if isinstance(self.bins, dict):
            key = channel.value if hasattr(channel, 'value') else str(channel).lower()
            raw = self.bins.get(channel, self.bins.get(key, self.bins.get('mono', None)))
            if raw is None and self.bins:
                raw = next(iter(self.bins.values()))
            if raw is not None:
                return np.asarray(raw, dtype=np.float32)
            return np.array([], dtype=np.float32)

        return np.asarray(self.bins, dtype=np.float32)

    def pack_fft(
        self,
        intervalUpperF: List[float],
        channel: Union[Channel, str] = Channel.MONO
    ) -> List[float]:
        """
        Packs continuous FFT bins into octave intervals using the snapshot's
        own sample rate and dynamic calibration.
        """
        raw_bins = self.get_bins(channel)
        if len(raw_bins) <= 1:
            return [0.0] * len(intervalUpperF)

        startbin = 1  # Ignore DC offset (bin 0)
        spectrumBands = []
        num_raw_bins = len(raw_bins)

        # Uses the snapshot's own dynamic bin_bandwidth
        bandwidth = self.bin_bandwidth

        for band in intervalUpperF:
            bincount = startbin

            while bincount * bandwidth <= band and bincount < num_raw_bins:
                bincount += 1

            band_slice = raw_bins[startbin:bincount]
            if len(band_slice) > 0:
                mean_val = float(np.mean(band_slice))
            else:
                mean_val = float(raw_bins[min(startbin, num_raw_bins - 1)])

            # Decibel conversion
            level = 20.0 * np.log10(mean_val + 1e-7)

            # Normalise using snapshot's dynamic floor and scale
            pc = (self.floor_db + level) / self.dyn_scale
            spectrumBands.append(max(0.0, min(1.0, pc)))

            startbin = bincount

        return spectrumBands


@dataclass(frozen=True)
class MediaSnapshot:
    """Immutable track and transport metadata payload pumped once per render tick."""
    track: str = ""
    artist: str = ""
    album: str = ""
    duration: float = 0.0
    elapsed: float = 0.0
    volume: float = 0.0
    volume_db: float = 0.0
    source: str = ""
    format: str = ""
    sample_rate: str = ""
    playing: bool = False
    album_art: Optional[Any] = None
    artist_art: Optional[Any] = None

    @property
    def progress_pc(self) -> float:
        """Playback progress ratio clamped between 0.0 and 1.0."""
        if self.duration <= 0.0:
            return 0.0
        return min(1.0, max(0.0, self.elapsed / self.duration))

    def get_art(self, key: str = "album") -> Optional[Any]:
        """Retrieve album or artist artwork surface."""
        return self.artist_art if "artist" in str(key).lower() else self.album_art