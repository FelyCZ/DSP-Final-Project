# import numpy as np
#
# from typing import Self
#
# from matplotlib import pyplot as plt
# from matplotlib.figure import Figure
#
# from scipy.interpolate import CubicSpline
# from scipy.fft import rfft, rfftfreq
#
# type Segment = tuple[np.float64, np.float64, np.float64, np.float64]
#
#
# class AccelerationData:
#     @classmethod
#     def from_csv(cls, filepath: str) -> Self:
#         data = np.loadtxt(filepath, delimiter=",", skiprows=1)
#         return cls(data)
#
#     def __init__(self, data: np.ndarray):
#         self.data = data
#
#         self.__extract_data()
#         self.__extract_measurement_info()
#
#     def __extract_data(self) -> None:
#         self.t: np.ndarray = self.data[:, 0]
#         self.x: np.ndarray = self.data[:, 1]
#         self.y: np.ndarray = self.data[:, 2]
#         self.z: np.ndarray = self.data[:, 3]
#         self.absolute: np.ndarray = self.data[:, 4]
#
#     def __extract_measurement_info(self) -> None:
#         self.size: int = len(self.t)
#         self.total_time: np.float64 = np.float64(self.t[-1] - self.t[0])
#         self.sampling_freq: np.float64 = np.float64(1.0 / np.median(np.diff(self.t)))
#
#         self.segment_threshold = self.absolute_percentile(75)
#
#     def print_info(self) -> None:
#         print(f"-> sample size: {self.size}")
#         print(f"-> total time: {self.total_time:.3f} [s]")
#         print(f"-> sampling frequency: {self.sampling_freq:.2f} [Hz]")
#
#     # noinspection SpellCheckingInspection,DuplicatedCode
#     def plot_data(self, figsize: tuple[int, int] = (15, 7)) \
#             -> tuple[Figure, list[plt.Axes]]:
#         fig, axs = plt.subplots(4, figsize=figsize, sharex=True)
#         axs[0].plot(self.t, self.x)
#         axs[0].set_ylabel("x [m/s^2]")
#         axs[1].plot(self.t, self.y)
#         axs[1].set_ylabel("y [m/s^2]")
#         axs[2].plot(self.t, self.z)
#         axs[2].set_ylabel("z [m/s^2]")
#         axs[3].plot(self.t, self.absolute)
#         axs[3].set_ylabel("absolute [m/s^2]")
#
#         return fig, axs
#
#     # noinspection DuplicatedCode,SpellCheckingInspection
#     def plot_segments(self, segments: np.ndarray, segments_mask: np.ndarray, figsize: tuple[int, int] = (15, 7)) -> \
#             tuple[
#                 Figure, list[plt.Axes]]:
#         fig, axs = plt.subplots(5, figsize=figsize, sharex=True)
#         # get the same plot as plot_data
#         axs[0].plot(self.t, self.x)
#         axs[0].set_ylabel("x [m/s^2]")
#         axs[1].plot(self.t, self.y)
#         axs[1].set_ylabel("y [m/s^2]")
#         axs[2].plot(self.t, self.z)
#         axs[2].set_ylabel("z [m/s^2]")
#         axs[3].plot(self.t, self.absolute)
#         axs[3].set_ylabel("absolute [m/s^2]")
#
#         # add threshold line to absolute subplot
#         axs[3].axhline(self.segment_threshold, color='tab:red', linestyle='--',
#                        label=f'threshold={self.segment_threshold:.3f}')
#         axs[3].legend(loc='upper right')
#
#         # add mask subplot
#         axs[4].plot(self.t, segments_mask.astype(int), color='tab:green', linewidth=1)
#         axs[4].set_ylabel('is segment')
#         axs[4].set_yticks([False, True])
#         axs[4].set_xlabel('t [s]')
#
#         # add segments to all subplots
#         for idx, (s, e, s_idx, e_idx) in enumerate(segments):
#             # for x, y, z and absolute subplots
#             for i in range(4):
#                 axs[i].axvspan(s, e, color='tab:green', alpha=0.15)
#
#             # for mask subplot, also add label
#             axs[4].axvspan(s, e, color='tab:green', alpha=0.3)
#             axs[4].text((s + e) / 2, axs[4].get_ylim()[1] * 1 / 2, f'{idx}', ha='center', va='center', fontsize=20,
#                         color='black', rotation=0,
#                         bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', pad=2.0))
#
#         return fig, axs
#
#     def resample(self, target_freq: float) -> Self:
#         # time vector
#         n_samples_target = int(target_freq * self.total_time)
#         res_t = np.linspace(self.t[0], self.total_time, n_samples_target)
#
#         # spline interpolation of acceleration data
#         spline_interpol = CubicSpline(self.t, self.data[:, [1, 2, 3, 4]])
#         res_accel = spline_interpol(res_t)
#
#         # combine time and acceleration data
#         res_data = np.c_[res_t, res_accel]
#         return AccelerationData(res_data)
#
#     def segment(self, min_period: float = None,
#                 threshold: float = None) -> tuple[np.ndarray, np.ndarray]:
#         if threshold is None:
#             threshold = self.segment_threshold
#
#         if min_period is None or min_period <= 0:
#             min_period = 1.0
#
#         min_samples: int = int(np.ceil(min_period * self.sampling_freq))
#
#         segments_mask: np.ndarray = (self.absolute >= threshold)
#
#         # binary closing (to close gaps smaller than min_period)
#         kernel = np.ones(min_samples, dtype=np.bool)
#         closed_mask = np.convolve(segments_mask, kernel, mode="same") > 0
#         segments_mask = segments_mask | closed_mask
#
#         diff = np.diff(segments_mask.astype(np.bool), prepend=0, append=0)
#         start_indices = np.where(diff == 1)[0]
#         end_indices = np.where(diff == -1)[0]
#
#         # segments = list[(start time, end time, start index, end index))]
#         segments: list[Segment] = []
#         for start, end in zip(start_indices, end_indices):
#             segment_size = end - start
#             if segment_size >= min_samples:
#                 segments.append((np.float64(self.t[start]), np.float64(self.t[end - 1]), start, end - 1))
#             else:
#                 segments_mask[start:end] = np.bool_(False)
#
#         return np.array(segments, dtype=np.float64), segments_mask
#
#     def absolute_percentile(self, percentile: float) -> np.float64:
#         return np.float64(np.percentile(self.absolute, percentile))
#
#
# class FFTData:
#     def __init__(self, freq_fft: np.ndarray, x_fft: np.ndarray, y_fft: np.ndarray, z_fft: np.ndarray):
#         self.freq = freq_fft
#         self.x = x_fft
#         self.y = y_fft
#         self.z = z_fft
#
#     # noinspection SpellCheckingInspection,DuplicatedCode
#     def plot(self, figsize: tuple[int, int] = (15, 7)) -> tuple[Figure, list[plt.Axes]]:
#         fig, axs = plt.subplots(3, figsize=figsize, sharex=True)
#         axs[0].plot(self.freq, self.x)
#         axs[0].set_ylabel("x [m/s^2]")
#         axs[1].plot(self.freq, self.y)
#         axs[1].set_ylabel("y [m/s^2]")
#         axs[2].plot(self.freq, self.z)
#         axs[2].set_ylabel("z [m/s^2]")
#         axs[2].set_xlabel("frequency [Hz]")
#
#         return fig, axs
#
#     def extract_features(self, f_low: float = 8.0, f_high: float = 12.0) -> tuple[float, float, float]:
#         if self.freq is None or self.freq.size == 0:
#             return 0.0, 0.0, 0.0
#
#         # boolean mask for the desired band
#         band = (self.freq >= f_low) & (self.freq <= f_high)
#         if not np.any(band):
#             return 0.0, 0.0, 0.0
#
#         f = self.freq[band]
#         # magnitude spectra are amplitudes; energy ~ integral of amplitude^2 over frequency
#         energy_total_x = float(np.trapezoid(self.x ** 2, self.freq))
#         energy_total_y = float(np.trapezoid(self.y ** 2, self.freq))
#         energy_total_z = float(np.trapezoid(self.z ** 2, self.freq))
#
#         energy_x = float(np.trapezoid(self.x[band] ** 2, f))
#         energy_y = float(np.trapezoid(self.y[band] ** 2, f))
#         energy_z = float(np.trapezoid(self.z[band] ** 2, f))
#
#         re_x = energy_x / energy_total_x
#         re_y = energy_y / energy_total_y
#         re_z = energy_z / energy_total_z
#
#         return re_x, re_y, re_z
#
#
# # noinspection DuplicatedCode
# class FeatureExtractor:
#     def __init__(self,
#                  orig_data: AccelerationData,
#                  selected_segments: np.ndarray,
#                  window_length: float = 1.0
#                  ):
#         self.orig_data = orig_data
#         self.segments = selected_segments
#         self.window_length = window_length
#
#         self.__extract_acceleration_data_from_segments(selected_segments)
#         self.__window_data()
#         self.__fft()
#         self.__extract_features()
#
#     def __extract_acceleration_data_from_segments(self, segments: np.ndarray) -> None:
#         arr_t, arr_x, arr_y, arr_z = [], [], [], []
#         for segment in segments:
#             start = segment[2]
#             end = segment[3]
#
#             arr_t.append(self.orig_data.t[int(start):int(end)])
#             arr_x.append(self.orig_data.x[int(start):int(end)])
#             arr_y.append(self.orig_data.y[int(start):int(end)])
#             arr_z.append(self.orig_data.z[int(start):int(end)])
#
#         self.t = arr_t
#         self.x = arr_x
#         self.y = arr_y
#         self.z = arr_z
#
#
#     def __create_windows(self, t: list, x: list, y: list, z: list, window_length: int = None) -> tuple[
#         np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
#
#         if window_length is None:
#             window_length = int(self.window_length * self.orig_data.sampling_freq)
#
#         t_length = len(t)
#         indices = np.arange(0, t_length, 1)
#         padding = t_length % window_length
#
#         if padding != 0:
#             indices = np.arange(0, t_length - padding, 1)
#
#         return (
#             t[indices].reshape(-1, window_length),
#             x[indices].reshape(-1, window_length),
#             y[indices].reshape(-1, window_length),
#             z[indices].reshape(-1, window_length)
#         )
#
#     def __window_data(self) -> None:
#         n_samples = int(self.window_length * self.orig_data.sampling_freq)
#         window_function = np.hanning(n_samples)
#
#         windows: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []
#
#         # for each segment
#         for (t, x, y, z) in zip(self.t, self.x, self.y, self.z):
#             win_t, win_x, win_y, win_z = self.__create_windows(t, x, y, z, n_samples)
#
#             # for each window in the segment
#             for (tw, xw, yw, zw) in zip(win_t, win_x, win_y, win_z):
#                 windows.append((
#                     tw,
#                     xw * window_function,
#                     yw * window_function,
#                     zw * window_function
#                 ))
#
#         self.windows = windows
#
#     def __fft(self) -> None:
#         period = 1 / self.orig_data.sampling_freq
#         fft_data: list[FFTData] = []
#
#         for (t, x, y, z) in self.windows:
#             samples = t.size
#
#             freq_fft = rfftfreq(samples, period)
#
#             x_fft = 2.0 / samples * np.abs(rfft(x))
#             y_fft = 2.0 / samples * np.abs(rfft(y))
#             z_fft = 2.0 / samples * np.abs(rfft(z))
#
#             fft_data.append(FFTData(
#                 freq_fft, x_fft, y_fft, z_fft
#             ))
#
#         self.fft_data = fft_data
#
#     def __extract_features(self, f_low: float = 8.0, f_high: float = 12.0) -> None:
#         features: list[tuple[float, float, float]] = []
#
#         for fft_data in self.fft_data:
#             re_x, re_y, re_z = fft_data.extract_features(f_low, f_high)
#             features.append((re_x, re_y, re_z))
#
#         self.features = np.array(features)
#
#     # noinspection SpellCheckingInspection,DuplicatedCode
#     def plot(self, figsize: tuple[int, int] = (15, 7)) -> tuple[Figure, list[plt.Axes]]:
#         freq = self.fft_data[0][0]
#         (mean_x, mean_y, mean_z) = np.mean(self.fft_data, axis=0)
#
#         fig, axs = plt.subplots(3, figsize=figsize, sharex=True)
#         axs[0].plot(freq, mean_x)
#         axs[0].set_ylabel("x [m/s^2]")
#         axs[1].plot(freq, mean_y)
#         axs[1].set_ylabel("y [m/s^2]")
#         axs[2].plot(freq, mean_z)
#         axs[2].set_ylabel("z [m/s^2]")
#         axs[2].set_xlabel("frequency [Hz]")
#
#         return fig, axs
