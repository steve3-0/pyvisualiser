#!/usr/bin/env python
"""
preDAC preamplifier project

Process Audio class
   - provides a full audio interface (ALSA loopback & CoreAudio)
   - manipulates audio packages
   - does Digital signal processing (4K Sliding Window FFT, octave bands, filtering)
   - manages real-time lock-free ring buffering and silence detection

baloothebear4
v1.0 April 2020
v1.1 Sept 2022
v2.4 Dec 2026   Phase 10 High-Efficiency 4K Sliding Window FFT & Pink Noise Tilt
"""

from scipy.stats import lognorm
import time
import math
import os
import wave
import threading
from queue import Queue, Empty, Full
import numpy as np
from scipy.fft import rfft
from scipy.signal import butter, lfilter
import pyaudio
import aubio
from events import Events

from pyvisualiser.core.audio_ring_buffer import AudioRingBuffer


# Constants
CHANNELS = 2
INFORMAT = pyaudio.paInt16
RATE = 44100
FRAME = 1024
FRAMESIZE = FRAME * CHANNELS
CRITICAL_TIME_MS = (FRAME / RATE) * 1000
maxValue = float(2**15)
SAMPLEPERIOD = FRAMESIZE / RATE
SMOOTHFACTOR = 0
AUDIO_QUEUE_MAXSIZE = 10

SILENCE_TIMEOUT_SEC = 10.0  # 10s of continuous silence sets is_silent flag
SILENCESAMPLES = 7 / SAMPLEPERIOD
PEAKSAMPLES = 0.7 / SAMPLEPERIOD
VUSAMPLES = 0.25 / SAMPLEPERIOD

RECORDSTATE = False
RECORDTIME = 30 * 60 / SAMPLEPERIOD / CHANNELS
RECORDPATH = "/home/pi/preDAC/rec/"
RECORDFILESUFFIX = "preDAC"
RECORDINGS_PATTERN = RECORDPATH + RECORDFILESUFFIX + "-%s.wav"

WINDOW = 12
FIRSTCENTREFREQ = 10
LASTCENTREFREQ = RATE // 3
OCTAVE = 3
NUMPADS = FRAME

# 4K FFT configuration (4096 samples sliding window)
FFT_SIZE = 4096
BINBANDWIDTH = RATE / FFT_SIZE
DCOFFSETSAMPLES = 200
TWOPI = 2 * 3.14152

VUGAIN = 0.09
RMSNOISEFLOOR = -70
DYNAMICRANGE = 50
SILENCETHRESHOLD = 0.001

PeakRange = DYNAMICRANGE - 5
VURange = DYNAMICRANGE - 20
PeakOff = -(RMSNOISEFLOOR + 10)
VUOff = -(RMSNOISEFLOOR + 10)


class WindowAve:
    """Class to find the moving average of a set of window of points."""
    def __init__(self, size):
        self.window = [1.0] * int(size)
        self.size = int(size)

    def average(self, data):
        self.window.insert(0, data)
        del self.window[-1]
        return sum(self.window) / len(self.window)

    def reset(self, type):
        if type == 'silence':
            self.window = [0.0] * int(self.size)
        else:
            self.window = [1.0] * int(self.size)


class AudioAnalyser:
    def __init__(self, rate=RATE, hop_s=int(FRAME / 2), win_s=FRAME):
        self.rate = rate
        self.hop_s = hop_s
        self.win_s = win_s

        self.tempo = aubio.tempo("default", win_s, hop_s, rate)
        self.pv = aubio.pvoc(win_s, hop_s)
        self.centroid_fn = aubio.specdesc("centroid", win_s)
        self.kurtosis_fn = aubio.specdesc("kurtosis", win_s)
        self.flux_fn = aubio.specdesc("complex", win_s)

        self.audioanalysis = {
            "beat": False, "bpm": 0.0, "centroid": 0.0,
            "kurtosis": 0.0, "flux": 0.0, "volume": 0.0
        }
        self.raw_bpm = 0.0
        self.alpha = 0.05
        self._stop_event = threading.Event()
        self.samples_queue = Queue(maxsize=20)
        self.thread = threading.Thread(target=self._analysis_loop, daemon=True)

    def start(self):
        if not self.thread.is_alive():
            self.thread.start()

    def stop(self):
        self._stop_event.set()
        if self.thread.is_alive():
            self.thread.join(timeout=1.0)
        try:
            while not self.samples_queue.empty():
                self.samples_queue.get_nowait()
        except Empty:
            pass

    def add_samples(self, samples):
        try:
            self.samples_queue.put_nowait(samples)
        except Full:
            pass

    def _analysis_loop(self):
        while not self._stop_event.is_set():
            try:
                samples = self.samples_queue.get(timeout=1.0)
            except Empty:
                continue

            if samples.dtype != np.float32:
                samples = samples.astype(np.float32)

            if len(samples) != self.hop_s:
                continue

            try:
                fftgrain = self.pv(samples)
                cent = self.centroid_fn(fftgrain)[0]
                flat = self.kurtosis_fn(fftgrain)[0]
                flux = self.flux_fn(fftgrain)[0]

                is_beat_vec = self.tempo(samples)
                is_beat = is_beat_vec[0] != 0

                if is_beat:
                    self.audioanalysis["beat"] = True
                    self.raw_bpm = self.tempo.get_bpm()

                vol = min(np.sqrt(np.mean(samples**2)) * 20.0, 1.0)
                norm_cent = min(cent / (self.rate / 80.0), 1.0)
                norm_flat = min(flat / 120.0, 1.0)
                norm_flux = min(flux / 120.0, 1.0)
                norm_bpm = min(self.raw_bpm / 180.0, 1.0)

                self.audioanalysis["centroid"] = (norm_cent * self.alpha) + (self.audioanalysis["centroid"] * (1.0 - self.alpha))
                self.audioanalysis["kurtosis"] = (norm_flat * self.alpha) + (self.audioanalysis["kurtosis"] * (1.0 - self.alpha))
                self.audioanalysis["flux"] = (norm_flux * self.alpha) + (self.audioanalysis["flux"] * (1.0 - self.alpha))
                self.audioanalysis["volume"] = (vol * self.alpha) + (self.audioanalysis["volume"] * (1.0 - self.alpha))
                self.audioanalysis["bpm"] = (norm_bpm * self.alpha) + (self.audioanalysis["bpm"] * (1.0 - self.alpha))

            except Exception as e:
                print(f"AudioAnalyser._analysis_loop> Aubio error: {e}")

    def get_state(self):
        state = self.audioanalysis.copy()
        self.audioanalysis["beat"] = False
        return state


class AudioData:
    def __init__(self):
        data = np.ones(50, dtype=np.float32) * 0.5
        data_s = np.arange(FRAMESIZE, dtype=np.float32)

        self.vu = {'left': 0.5, 'right': 0.5, 'mono': 0.5}
        self.peak = {'left': 0.8, 'right': 0.8, 'mono': 0.8}
        self.vumax = {'left': 0.01, 'right': 0.01, 'mono': 0.01}
        self.peakmax = {'left': 3.9, 'right': 3.9, 'mono': 3.9}
        self.spectrum = {'left': data, 'right': data, 'mono': data}
        self.bins = {'left': data, 'right': data, 'mono': data_s}
        self.samples = {'left': data_s, 'right': data_s, 'mono': data_s}
        self.oldsamples = {'left': data_s, 'right': data_s, 'mono': data_s}
        self.spectra = {'left': data_s, 'right': data_s, 'mono': data_s}
        self.signal_detected = False
        self.bpm = 0.0
        self.bass = 0.0
        self.treble = 0.0
        self.peakwindow = {'left': WindowAve(PEAKSAMPLES), 'right': WindowAve(PEAKSAMPLES), 'mono': WindowAve(PEAKSAMPLES)}
        self.vuwindow = {'left': WindowAve(VUSAMPLES), 'right': WindowAve(VUSAMPLES), 'mono': WindowAve(VUSAMPLES)}
        self.recordfile = self.find_next_file(RECORDINGS_PATTERN)

    def filter(self, signal, fc):
        return signal

    def printPower(self, power, fCentre):
        print("%6.1f @f=%-5d %s" % (power, fCentre, "*" * int(self.filter(power, fCentre))))

    def seeData(self, data, title):
        line = "[%d] %s\n" % (len(data), title)
        for i in range(len(data)):
            line += "%6d " % data[i]
            if i % 16 == 15:
                print(line)
                line = ""

    def _print(self):
        pass


class AudioProcessor(AudioData):
    def __init__(self, events, device='BlackHole 2ch'):
        self.events = events
        self.recorder = pyaudio.PyAudio()
        self.audio_available = False

        self.find_device_index(device)

        self.recordingState = RECORDSTATE
        self.recording = []
        self.analysis = AudioAnalyser(rate=RATE)
        super().__init__()

        self.peakC = RMSNOISEFLOOR
        self.minC = maxValue
        self.dc = []
        self.readtime = []

        # Silence timing state: 10s continuous timeout to trigger ScreenSaver
        self.silence_timeout = SILENCE_TIMEOUT_SEC
        self.last_signal_time = time.time()
        self.is_silent = False
        self.silence = WindowAve(SILENCESAMPLES)

        # Ring buffer setup
        self.ring_buffer = AudioRingBuffer(capacity=32768, max_chunk=FRAMESIZE)

        # 4K Sliding Window FFT Setup (In-place float32 buffers)
        self.fft_size = FFT_SIZE
        self.window = np.kaiser(self.fft_size, WINDOW).astype(np.float32)
        
        # Precomputed normalization denominator (coherent gain scale)
        self.window_scale = float(max(np.sum(self.window) / 2.0, 1e-9) * maxValue)

        self.fft_history = {
            'left': np.zeros(self.fft_size, dtype=np.float32),
            'right': np.zeros(self.fft_size, dtype=np.float32),
        }

        dev_name = "Mock/None"
        if self.device is not None:
            try:
                dev_name = self.recorder.get_device_info_by_index(self.device).get('name', 'Unknown')
            except Exception:
                dev_name = f"Index {self.device}"

        print("AudioProcessor.__init__> ready and reading from soundcard %s, Recording is %s" % (dev_name, self.recordingState))
        self.audio_queue = Queue(maxsize=AUDIO_QUEUE_MAXSIZE)

    @property
    def bin_bandwidth(self) -> float:
        """Dynamic bandwidth per FFT bin based on live sample rate and 4K FFT size."""
        return float(RATE / self.fft_size)

    @property
    def floor_db(self) -> float:
        return float(-self.minC) if hasattr(self, 'minC') else 72.0

    @property
    def dyn_scale(self) -> float:
        if hasattr(self, 'peakC') and hasattr(self, 'minC'):
            return float(max(0.001, self.peakC - self.minC))
        return 112.0

    @property
    def framesize(self):
        return FRAME

    def find_device_index(self, device):
        p = self.recorder
        self.device = None
        try:
            for i in range(p.get_device_count()):
                info = p.get_device_info_by_index(i)
                if info.get('maxInputChannels', 0) > 0 and device.lower() in info['name'].lower():
                    self.device = i
                    return

            if self.device is None and p.get_device_count() > 0:
                try:
                    default_info = p.get_default_input_device_info()
                    self.device = default_info['index']
                except Exception:
                    for i in range(p.get_device_count()):
                        if p.get_device_info_by_index(i).get('maxInputChannels', 0) > 0:
                            self.device = i
                            break
        except Exception as e:
            print(f"AudioProcessor.find_device_index> Warning: {e}")
            self.device = None

    def start_capture(self):
        try:
            self.stream = self.recorder.open(
                format=INFORMAT, rate=RATE, channels=CHANNELS, input=True,
                input_device_index=self.device, frames_per_buffer=FRAMESIZE,
                stream_callback=self.callback
            )
            self.stream.start_stream()
            self.analysis.start()
            print("AudioProcessor.start_capture> ADC/DAC ready ", self.recorder.get_device_info_by_index(self.device)['name'], " index>", self.device)
        except Exception as e:
            print("AudioProcessor.start_capture> ADC/DAC not available", e)

    def stop_capture(self):
        try:
            self.analysis.stop()
            self.stream.stop_stream()
            self.stream.close()
            self.recorder.terminate()
        except Exception as e:
            print("AudioProcessor.Stop_capture> error", e)

    def callback(self, in_data, frame_count, time_info, status):
        if status & pyaudio.paInputOverflow:
            pass
        self.ring_buffer.write(in_data)
        return (None, pyaudio.paContinue)

    def get_analysis(self):
        if hasattr(self, 'analysis'):
            return self.analysis.get_state()
        return None

    def is_audio_available(self):
        """
        Pulls audio frames from the ring buffer and slides new samples into the 4K history.
        Uses in-place memory view shifts (zero heap reallocation).
        """
        self.audio_available = False
        data = self.ring_buffer.read(FRAMESIZE)
        if data is not None:
            try:
                self.samples['left'] = data[0::2]
                self.samples['right'] = data[1::2]
                mono_int16 = np.mean(data.reshape(-1, CHANNELS), axis=1).astype(np.int16)
                self.samples['mono'] = mono_int16
                mono_float32 = mono_int16.astype(np.float32) / 32768.0

                # Zero-allocation in-place sliding buffer shift
                for ch in ('left', 'right'):
                    chunk = self.samples[ch].astype(np.float32)
                    n = len(chunk)
                    buf = self.fft_history[ch]
                    if n >= self.fft_size:
                        buf[:] = chunk[-self.fft_size:]
                    else:
                        buf[:-n] = buf[n:]
                        buf[-n:] = chunk

                hop_s = self.analysis.hop_s
                for i in range(0, len(mono_float32), hop_s):
                    chunk = mono_float32[i : i + hop_s]
                    if len(chunk) == hop_s:
                        self.analysis.add_samples(chunk)

                if self.recording:
                    self.record(data)

                self.audio_available = True
            except Exception as e:
                print(f"AudioProcessor.is_audio_available> Error: {e}")
                self.audio_available = False

        return self.audio_available

    def start_recording(self):
        self.recordingState = True

    def stop_recording(self):
        self.recordingState = False
        self.saveRecording()
        self.recording = []
        self.events.Audio('recording_stopped')

    def record(self, data):
        if self.recordingState:
            self.recording.append(data)
            if len(self.recording) > RECORDTIME:
                self.stop_recording()
            elif len(self.recording) % SAMPLEPERIOD == 1:
                print("AudioProcessor.record> recorded %fs audio " % (len(self.recording) / SAMPLEPERIOD))

    def saveRecording(self):
        self.recordfile = self.find_next_file(RECORDINGS_PATTERN)
        print('Finished recording to ', self.recordfile)
        try:
            wf = wave.open(self.recordfile, 'wb')
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(self.recorder.get_sample_size(INFORMAT))
            wf.setframerate(RATE)
            wf.writeframes(b''.join(self.recording))
            wf.close()
        except Exception as e:
            print("AudioProcessor.save_recording> ", e)

    def find_next_file(self, path_pattern):
        i = 1
        while os.path.exists(path_pattern % i):
            i = i * 2

        a, b = (i // 2, i)
        while a + 1 < b:
            c = (a + b) // 2
            a, b = (c, b) if os.path.exists(path_pattern % c) else (a, c)

        return path_pattern % b

    def process(self, bass=500, treble=5000):
        # Pass channel names directly to trigger the 4K historical sliding window
        self.bins['left'] = self.calcFFT('left')
        self.bins['right'] = self.calcFFT('right')
        self.bins['mono'] = (self.bins['left'] + self.bins['right']) * 0.5

        self.vu['left'] = self.VU('left')
        self.vu['right'] = self.VU('right')
        self.vu['mono'] = self.VU('mono')
        self.audioanalysis = self.analysis.get_state()

        self.detectSilence()

        if self.signal_detected:
            if self.audioanalysis.get('beat', False):
                self.trigger_detected.append('beat')

        # Frequency energy extraction scaled for 4K bin resolution (bw ≈ 10.76 Hz)
        bins = self.bins['mono']
        if len(bins) > 1:
            # Bass: up to ~300 Hz (300 / 10.76 ≈ 28 bins)
            bass_cutoff_bin = min(len(bins), 28)
            bass_energy = np.mean(bins[1:bass_cutoff_bin])
            target_bass = np.clip(bass_energy * 4.0, 0.0, 1.0)
            self.bass = (self.bass * 0.8) + (target_bass * 0.2)

            # Treble: above ~3 kHz (3000 / 10.76 ≈ 280 bins)
            treble_cutoff_bin = min(len(bins) - 1, 280)
            treble_energy = np.mean(bins[treble_cutoff_bin:])
            target_treble = np.clip(treble_energy * 8.0, 0.0, 1.0)
            self.treble = (self.treble * 0.8) + (target_treble * 0.2)

        self.trigger_detected = []

    def detectSilence(self):
        signal_level = (self.vu['left'] + self.vu['right']) * 0.5
        ave_level = self.silence.average(signal_level)
        now = time.time()

        if signal_level > SILENCETHRESHOLD:
            self.last_signal_time = now
            if self.is_silent or not self.signal_detected:
                self.is_silent = False
                self.signal_detected = True
                self.events.Audio('signal_detected')
        else:
            if not self.is_silent and (now - self.last_signal_time >= self.silence_timeout):
                self.is_silent = True
                self.signal_detected = False
                self.events.Audio('silence_detected')

    def createBands(self, spacing, fcentre=FIRSTCENTREFREQ, flast=LASTCENTREFREQ):
        flast = LASTCENTREFREQ if flast is None else flast
        intervalUpperF = []
        centres = []
        startbin = 1
        FFACTOR = math.pow(2, 1.0 / float(2 * spacing))
        intervalUpper = fcentre * FFACTOR
        bw = self.bin_bandwidth

        while intervalUpper < flast:
            bincount = startbin
            fcentre = fcentre * math.pow(2, float(1.0 / spacing))
            intervalUpper = fcentre * FFACTOR

            # Do not append the first band edge beyond the requested limit.
            # The loop condition checks the previous edge, so without this
            # guard the final generated band can overshoot flast by one step.
            if intervalUpper >= flast:
                break

            if bincount * bw > intervalUpper:
                continue
            else:
                while (bincount + 1) * bw <= intervalUpper:
                    bincount += 1
                intervalUpperF.append(intervalUpper)
                centres.append(fcentre)

            startbin = bincount + 1
        return intervalUpperF

    def VU(self, channel):
        normalized_data = self.samples[channel] / maxValue
        rms = np.sqrt(np.mean(np.square(normalized_data)))
        if np.isnan(rms):
            rms = 0.0
        return min(1.0, rms / VUGAIN)

    def reduceSamples(self, channel, reduceby, rms=True):
        normalised_samples = self.samples[channel] / maxValue
        if reduceby == 0:
            reduceby = 1
        end = reduceby * int(len(normalised_samples) / reduceby)
        rms_reshaped_samples = np.sqrt(np.mean(np.square(normalised_samples[:end].reshape(-1, reduceby)), axis=1)) / 0.2
        reshaped_samples = np.mean(normalised_samples[:end].reshape(-1, reduceby), axis=1) / 0.2
        if rms:
            return rms_reshaped_samples.tolist()
        else:
            return reshaped_samples.tolist()

    def floor(self, x, y):
        return x if x > y else y

    def calcReadtime(self, start=True):
        if start:
            self.startreadtime = time.time()
        else:
            self.readtime.append(time.time() - self.startreadtime)
            if len(self.readtime) > 100:
                del self.readtime[0]

    def calcDCoffset(self, data):
        self.dc.append(np.mean(data))
        if len(self.dc) > DCOFFSETSAMPLES:
            del self.dc[0]
        self.dcoffset = sum(self.dc) / len(self.dc)
        return self.dcoffset

    def calcFFT(self, channel_or_data):
        """
        4096-point sliding window rFFT running strictly in float32.
        Uses precomputed coherent-gain denominator to avoid per-call summation.
        """
        if isinstance(channel_or_data, str) and channel_or_data in self.fft_history:
            buf = self.fft_history[channel_or_data]
        else:
            raw = np.asarray(channel_or_data, dtype=np.float32)
            if len(raw) >= self.fft_size:
                buf = raw[-self.fft_size:]
            else:
                buf = np.zeros(self.fft_size, dtype=np.float32)
                # An empty input represents silence. Avoid raw[-0:], which is
                # the entire destination buffer and cannot accept an empty array.
                if raw.size:
                    buf[-raw.size:] = raw

        # Fast float32 in-place windowing and rFFT
        windowed = buf * self.window
        spectrum = rfft(windowed)
        return np.abs(spectrum) / self.window_scale

    @staticmethod
    def _pink_tilt_db(freq_hz: float, slope_db_per_oct: float = 3.0, anchor_hz: float = 1000.0) -> float:
        if freq_hz <= 0.0:
            return 0.0
        return slope_db_per_oct * math.log2(freq_hz / anchor_hz)

    def packFFT(self, intervalUpperF, channel='left', tilt_db_per_oct=1.0):
        """
        Calculates power per band via Root-Sum-Square (RSS), applies pink noise tilt,
        and normalizes over dynamic range.
        """
        bins = self.bins[channel]
        power = np.square(bins)
        bw = self.bin_bandwidth
        startbin = 1
        spectrumBands = []
        num_bins = len(power)

        for band in intervalUpperF:
            endbin = startbin
            while endbin < num_bins and (endbin * bw) <= band:
                endbin += 1

            if endbin > startbin:
                band_power = float(np.sum(power[startbin:endbin]))
                f_centre = math.sqrt(max(startbin * bw, bw) * max(band, bw))
            else:
                band_power = float(power[min(startbin, num_bins - 1)])
                f_centre = max(band, bw)

            level_db = 10.0 * math.log10(band_power + 1e-14)
            level_db += self._pink_tilt_db(f_centre, tilt_db_per_oct)
            spectrumBands.append(self.normalise(level_db))
            startbin = endbin

        return spectrumBands

    def normalise(self, level):
        """Convert from dB into a percentage clamped to [0.0, 1.0]."""
        self.dynamicRange(level)
        floor = -self.minC
        scale = max(0.001, self.peakC + floor)
        pc = (floor + level) / scale
        return max(0.0, min(1.0, pc))

    def printSpectrum(self, octave, intervalUpperF, left=True):
        FFACTOR = math.pow(2, 1.0 / float(2 * octave))
        power = self.spectrum['left'] if left else self.spectrum['right']
        for i in range(len(power)):
            fCentre = intervalUpperF[i] / FFACTOR
            self.printPower(power[i], fCentre)
        print("--------------")

    def getSpectrum(self, octave=OCTAVE, intervalUpperF=None, left=True):
        if intervalUpperF is None:
            intervalUpperF = self.createBands(octave)
        FFACTOR = math.pow(2, 1.0 / float(2 * octave))
        power = self.spectrum['left'] if left else self.spectrum['right']
        channelPower = []
        for i in range(len(power)):
            fCentre = intervalUpperF[i] / FFACTOR
            channelPower.append(self.filter(power[i], fCentre))
        return channelPower

    def leftCh(self):
        return self.getSpectrum()

    def rightCh(self):
        return self.getSpectrum(left=False)

    def dynamicRange(self, level):
        if level > self.peakC:
            self.peakC = level
        if level < self.minC:
            if level < RMSNOISEFLOOR:
                level = RMSNOISEFLOOR
            self.minC = level

    def rmsPower(self, y):
        return np.abs(np.mean(np.square(y)))

    def processstatus(self):
        text = "Process audio> signal det %s" % self.signal_detected
        text += "\n L%10f-^%10f^%10f\t%10f R" % (self.vu['left'], self.peak['left'], self.peak['right'], self.vu['right'])
        text += "\n Peak Spectrum L:%f, R:%f" % (max(self.bins['left']), max(self.bins['right']))
        return text

    def butterworth_coeffs(self, cutoff, order=5, type='lowpass'):
        return butter(order, cutoff, fs=RATE, btype=type, analog=False)

    def filter(self, data, cutoff, order=5, type='lowpass'):
        b, a = self.butterworth_coeffs(cutoff, order=order, type=type)
        y = lfilter(b, a, data)
        return y