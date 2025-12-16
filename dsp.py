from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np
from scipy.fft import rfftfreq, rfft
from scipy.interpolate import CubicSpline

type SegmentMask = np.ndarray


class AccelerationData:
    def __init__(self, t, x, y, z, threshold_percentile: float = 75.0):
        self.t = t
        self.x = x
        self.y = y
        self.z = z
        self.absolute = np.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

        self.sampling_freq: float = float(1 / np.median(np.diff(self.t)))
        self.size = len(self.t)
        self.duration = self.t[-1]

        self.threshold_percentile = threshold_percentile

    @classmethod
    def from_csv(cls, path) -> AccelerationData:
        data = np.loadtxt(path, delimiter=",", skiprows=1)
        start_time = data[0, 0]
        t = data[:, 0] - start_time
        x = data[:, 1]
        y = data[:, 2]
        z = data[:, 3]

        return cls(t, x, y, z)

    @classmethod
    def from_csv_matlab(cls, path) -> AccelerationData:
        data = np.loadtxt(path, delimiter=",", skiprows=1)
        start_time = data[0, 0]
        t = (data[:, 0] - start_time) / 1000.0
        x = data[:, 1]
        y = data[:, 2]
        z = data[:, 3]

        return cls(t, x, y, z)

    def __repr__(self) -> str:
        return f"AccelerationData(size={self.size}, duration={self.duration:.2f}s, sampling_freq={self.sampling_freq:.2f}Hz)"

    def resample(self, target_freq: float = 100.0) -> AccelerationData:
        n_samples_target = int(target_freq * self.duration)
        res_t = np.linspace(self.t[0], self.duration, n_samples_target)

        x_interpol = CubicSpline(self.t, self.x)
        y_interpol = CubicSpline(self.t, self.y)
        z_interpol = CubicSpline(self.t, self.z)

        return AccelerationData(res_t, x_interpol(res_t), y_interpol(res_t), z_interpol(res_t))

    def absolute_percentile(self, percentile: float) -> np.float64:
        return np.float64(np.percentile(self.absolute, percentile))

    def segment_threshold(self):
        return self.absolute_percentile(self.threshold_percentile)

    def __get_segments(self, threshold: float, min_samples: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        mask: SegmentMask = (self.absolute >= threshold)
        kernel = np.ones(min_samples, dtype=np.bool)
        closed_mask = np.convolve(mask, kernel, mode="same") > 0
        mask = mask | closed_mask

        diff = np.diff(mask.astype(np.bool), prepend=0, append=0)
        start_indices = np.where(diff == 1)[0]
        end_indices = np.where(diff == -1)[0]
        return start_indices, end_indices, mask

    def segment(self,
                min_period: float = None
                ) -> tuple[list[Segment], SegmentMask]:

        threshold = self.segment_threshold()

        if min_period is None or min_period <= 0:
            min_period = 1.0

        min_samples: int = int(np.ceil(min_period * self.sampling_freq))

        # binary closing (to close gaps smaller than min_period)
        start_indices, end_indices, mask = self.__get_segments(threshold, min_samples)

        # remove segments smaller than min_samples
        segments_list: list[Segment] = []
        for start_idx, end_idx in zip(start_indices, end_indices):
            segment_size = end_idx - start_idx

            if segment_size >= min_samples:
                segments_list.append(Segment(self, start_idx, end_idx))
            else:
                mask[start_idx:end_idx] = np.bool_(False)

        return segments_list, mask


class SegmentType(Enum):
    FLAT = "flat"
    DOWN = "down"
    UP = "up"
    UNDEFINED = "undefined"


class Segment:
    def __init__(self, data: AccelerationData, start_index: int, end_index: int,
                 type: SegmentType = SegmentType.UNDEFINED):
        self.data: AccelerationData = data

        self.start_idx: int = start_index
        self.end_idx: int = end_index

        self.start: float = data.t[start_index]
        self.end: float = data.t[end_index]

        self.duration: float = self.end - self.start
        self.size: int = end_index - start_index

        self.type: SegmentType = type

        self.t = self.data.t[self.start_idx:self.end_idx]
        self.x = self.data.x[self.start_idx:self.end_idx]
        self.y = self.data.y[self.start_idx:self.end_idx]
        self.z = self.data.z[self.start_idx:self.end_idx]
        self.absolute = self.data.absolute[self.start_idx:self.end_idx]

    def __repr__(self):
        return f"Segment(start={self.start:.2f}, end={self.end:.2f}, duration={self.duration:.2f}s, size={self.size}, type={self.type.value})"

    def set_type(self, new_type: SegmentType):
        self.type = new_type

    def create_windows(self, window_length: float = 1.0) -> list[Window]:
        window_size = int(self.data.sampling_freq * window_length) + 1

        if self.duration < window_length or window_size <= 0:
            return []

        windows: list[Window] = []

        # append windows with size window_size, drop the last one if it's too small'
        idx = self.start_idx
        while idx + window_size <= self.end_idx:
            windows.append(Window(self, idx, idx + window_size))
            idx += window_size + 1

        return windows


class Window:
    def __init__(self, segment: Segment, start_index: int, end_index: int):
        self.segment: Segment = segment
        self.data: AccelerationData = segment.data

        self.start_idx: int = start_index
        self.end_idx: int = end_index

        self.start: float = self.data.t[start_index]
        self.end: float = self.data.t[end_index]

        self.duration: float = self.end - self.start
        self.size: int = end_index - start_index

        self.t = self.data.t[self.start_idx:self.end_idx]
        self.x = self.data.x[self.start_idx:self.end_idx]
        self.y = self.data.y[self.start_idx:self.end_idx]
        self.z = self.data.z[self.start_idx:self.end_idx]
        self.absolute = self.data.absolute[self.start_idx:self.end_idx]

    def __repr__(self):
        return f"Window(segment={self.segment.type.value}, start={self.start:.2f}, end={self.end:.2f}, duration={self.duration:.2f}s, size={self.size})"


class Spectrum:
    def __init__(self, period: float, freq: np.ndarray, x: np.ndarray, y: np.ndarray, z: np.ndarray,
                 absolute: np.ndarray, segment_type: SegmentType):
        self.freq: np.ndarray = freq
        self.x: np.ndarray = x
        self.y: np.ndarray = y
        self.z: np.ndarray = z
        self.absolute: np.ndarray = absolute

        self.period: float = period

        self.segment_type: SegmentType = segment_type

    def __repr__(self):
        return f"Spectrum(segment={self.segment_type.value}, period={self.period:.2f}s, num_freq={len(self.freq)})"

class Feature:
    def __init__(self, segment_type: SegmentType, std_x: float, std_y: float, std_z: float, re_x: float, re_y: float, re_z: float, f_low: float, f_high: float):
        self.segment_type = segment_type
        self.std_x = std_x
        self.std_y = std_y
        self.std_z = std_z
        self.re_x = re_x
        self.re_y = re_y
        self.re_z = re_z
        self.f_low = f_low
        self.f_high = f_high

    def __repr__(self):
        return f"Feature(segment={self.segment_type.value}, std_x={self.std_x:.2f}, std_y={self.std_y:.2f}, std_z={self.std_z:.2f}, re_x={self.re_x:.2f}, re_y={self.re_y:.2f}, re_z={self.re_z:.2f})"

class FeatureExtractor:
    def __init__(self, windows: list[Window], f_low: float = 8.0, f_high: float = 12.0):
        self.f_low = f_low
        self.f_high = f_high
        self.windows: list[Window] = windows
        self.spectra: list[Spectrum] = self.__fft()
        self.features: list[Feature] = self.__extract_features()

    def __fft(self) -> list[Spectrum]:
        spectrum_list: list[Spectrum] = []

        for window in self.windows:
            period: float = 1 / window.data.sampling_freq
            samples: int = window.size

            freq_fft = rfftfreq(samples, period)
            x_fft = 2.0 / samples * np.abs(rfft(window.x))
            y_fft = 2.0 / samples * np.abs(rfft(window.y))
            z_fft = 2.0 / samples * np.abs(rfft(window.z))

            spectrum_list.append(
                Spectrum(period, freq_fft, x_fft, y_fft, z_fft, window.absolute, window.segment.type)
            )

        return spectrum_list

    @staticmethod
    def __get_relative_energies(spectrum: Spectrum, band: SegmentMask) -> tuple[float, float, float]:
        f = spectrum.freq[band]
        # magnitude spectra are amplitudes; energy ~ integral of amplitude^2 over frequency

        # total energy in the spectrum
        energy_total_x = float(np.trapezoid(spectrum.x ** 2, spectrum.freq))
        energy_total_y = float(np.trapezoid(spectrum.y ** 2, spectrum.freq))
        energy_total_z = float(np.trapezoid(spectrum.z ** 2, spectrum.freq))

        # energy in the desired band
        energy_x = float(np.trapezoid(spectrum.x[band] ** 2, f))
        energy_y = float(np.trapezoid(spectrum.y[band] ** 2, f))
        energy_z = float(np.trapezoid(spectrum.z[band] ** 2, f))

        # relative energy for each direction
        re_x = energy_x / energy_total_x
        re_y = energy_y / energy_total_y
        re_z = energy_z / energy_total_z

        return re_x, re_y, re_z

    @staticmethod
    def __get_std(spectrum: Spectrum, band: SegmentMask) -> tuple[float, float, float]:
        return (
            float(np.std(spectrum.x[band])),
            float(np.std(spectrum.y[band])),
            float(np.std(spectrum.z[band]))
        )

    def __extract_features(self) -> list[Feature]:
        features: list[Feature] = []

        for spectrum in self.spectra:
            # boolean mask for the desired band
            band = (spectrum.freq >= self.f_low) & (spectrum.freq <= self.f_high)

            std_x, std_y, std_z = self.__get_std(spectrum, band)
            re_x, re_y, re_z = self.__get_relative_energies(spectrum, band)

            features.append(Feature(spectrum.segment_type, std_x, std_y, std_z, re_x, re_y, re_z, self.f_low, self.f_high))

        return features

