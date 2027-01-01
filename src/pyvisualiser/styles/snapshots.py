"""
Immutable telemetry value objects pumped once per render tick.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
import numpy as np

from pyvisualiser.styles.base_defs import Channel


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
    is_silent: bool = False  # Raised after 10s of continuous silence; cleared instantly on sound
    analysis: Dict[str, Union[float, bool]] = field(default_factory=dict)

    # Telemetry calibration metadata (dynamic across sample rates)
    sample_rate: int = 44100
    bin_bandwidth: float = 43.066
    floor_db: float = 72.0
    dyn_scale: float = 112.0

    def get_peak(self, channel: Union[Channel, str] = Channel.MONO) -> float:
        if not self.peaks:
            return 0.0
        key = channel.value if hasattr(channel, 'value') else str(channel).lower()
        val = self.peaks.get(channel, self.peaks.get(key, self.peaks.get('mono', None)))
        if val is None and self.peaks:
            val = next(iter(self.peaks.values()))
        return float(val) if val is not None else 0.0

    def get_samples(self, channel: Union[Channel, str] = Channel.MONO) -> Optional[np.ndarray]:
        if not self.samples:
            return None
        key = channel.value if hasattr(channel, 'value') else str(channel).lower()
        val = self.samples.get(channel, self.samples.get(key, self.samples.get('mono', None)))
        if val is None and self.samples:
            val = next(iter(self.samples.values()))
        return val

    def get_vu(self, channel: Union[Channel, str] = Channel.MONO) -> float:
        if not self.vu:
            return 0.0
        key = channel.value if hasattr(channel, 'value') else str(channel).lower()
        
        for k, val in self.vu.items():
            k_str = k.value if hasattr(k, 'value') else str(k).lower()
            if k_str == key:
                return float(val) if val is not None else 0.0
                
        val = self.vu.get('mono', next(iter(self.vu.values()) if self.vu else 0.0))
        return float(val) if val is not None else 0.0

    def get_bins(self, channel: Union[Channel, str] = Channel.MONO) -> np.ndarray:
        if self.bins is None:
            return np.array([], dtype=np.float32)

        if isinstance(self.bins, dict):
            if not self.bins:
                return np.array([], dtype=np.float32)
            key = channel.value if hasattr(channel, 'value') else str(channel).lower()
            raw = None
            for dict_key, val in self.bins.items():
                dict_str = dict_key.value if hasattr(dict_key, 'value') else str(dict_key).lower()
                if dict_str == key:
                    raw = val
                    break
            
            if raw is None and self.bins:
                raw = next(iter(self.bins.values()))
                
            if raw is not None:
                return np.asarray(raw, dtype=np.float32)
            return np.array([], dtype=np.float32)

        return np.asarray(self.bins, dtype=np.float32)

    def pack_fft(
        self,
        intervalUpperF: List[float],
        channel: Union[Channel, str] = Channel.MONO,
        gain: float = 3.0
    ) -> List[float]:
        raw_bins = self.get_bins(channel)
        if len(raw_bins) <= 1:
            return [0.0] * len(intervalUpperF)

        startbin = 1
        spectrumBands = []
        num_raw_bins = len(raw_bins)
        bandwidth = max(1.0, self.bin_bandwidth)

        for band in intervalUpperF:
            bincount = startbin
            if bincount < num_raw_bins:
                bincount += 1

            while bincount * bandwidth <= band and bincount < num_raw_bins:
                bincount += 1

            band_slice = raw_bins[startbin:bincount]
            if len(band_slice) > 0:
                mean_val = float(np.mean(band_slice))
            else:
                mean_val = float(raw_bins[min(startbin, num_raw_bins - 1)])

            db_val = 20.0 * np.log10(mean_val + 1e-6)
            min_db = -50.0
            max_db = 0.0
            normalized = (db_val - min_db) / (max_db - min_db)
            scaled_val = max(0.0, min(1.0, normalized * gain))
            spectrumBands.append(scaled_val)
            startbin = max(startbin + 1, bincount)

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
        if self.duration <= 0.0:
            return 0.0
        return min(1.0, max(0.0, self.elapsed / self.duration))

    def get_art(self, key: str = "album") -> Optional[Any]:
        return self.artist_art if "artist" in str(key).lower() else self.album_art