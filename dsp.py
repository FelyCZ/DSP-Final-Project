import numpy as np

from typing import Self

from matplotlib import pyplot as plt
from matplotlib.figure import Figure

from scipy.interpolate import CubicSpline


class AccelerationData:
    @classmethod
    def from_csv(cls, filepath: str) -> Self:
        data = np.loadtxt(filepath, delimiter=",", skiprows=1)
        return cls(data)

    def __init__(self, data: np.ndarray):
        self.data = data

        self.__extract_data()
        self.__extract_measurement_info()

    def __extract_data(self) -> None:
        self.t: np.ndarray = self.data[:, 0]
        self.x: np.ndarray = self.data[:, 1]
        self.y: np.ndarray = self.data[:, 2]
        self.z: np.ndarray = self.data[:, 3]
        self.absolute: np.ndarray = self.data[:, 4]

    def __extract_measurement_info(self) -> None:
        self.size: int = len(self.t)
        self.total_time: np.float64 = np.float64(self.t[-1] - self.t[0])
        self.sampling_freq: np.float64 = np.float64(1.0 / np.median(np.diff(self.t)))

        self.segment_threshold = self.absolute_percentile(75)

    def print_info(self) -> None:
        print(f"-> sample size: {self.size}")
        print(f"-> total time: {self.total_time:.3f} [s]")
        print(f"-> sampling frequency: {self.sampling_freq:.2f} [Hz]")

    # noinspection SpellCheckingInspection,DuplicatedCode
    def plot_data(self, figsize: tuple[int, int] = (15, 7)) \
            -> tuple[Figure, list[plt.Axes]]:
        fig, axs = plt.subplots(4, figsize=figsize, sharex=True)
        axs[0].plot(self.t, self.x)
        axs[0].set_ylabel("x [m/s^2]")
        axs[1].plot(self.t, self.y)
        axs[1].set_ylabel("y [m/s^2]")
        axs[2].plot(self.t, self.z)
        axs[2].set_ylabel("z [m/s^2]")
        axs[3].plot(self.t, self.absolute)
        axs[3].set_ylabel("absolute [m/s^2]")

        return fig, axs

    # noinspection DuplicatedCode,SpellCheckingInspection
    def plot_segments(self, segments: np.ndarray, segments_mask: np.ndarray, figsize: tuple[int, int] = (15, 7)) -> \
            tuple[
                Figure, list[plt.Axes]]:
        fig, axs = plt.subplots(5, figsize=figsize, sharex=True)
        # get the same plot as plot_data
        axs[0].plot(self.t, self.x)
        axs[0].set_ylabel("x [m/s^2]")
        axs[1].plot(self.t, self.y)
        axs[1].set_ylabel("y [m/s^2]")
        axs[2].plot(self.t, self.z)
        axs[2].set_ylabel("z [m/s^2]")
        axs[3].plot(self.t, self.absolute)
        axs[3].set_ylabel("absolute [m/s^2]")

        # add threshold line to absolute subplot
        axs[3].axhline(self.segment_threshold, color='tab:red', linestyle='--',
                       label=f'threshold={self.segment_threshold:.3f}')
        axs[3].legend(loc='upper right')

        # add mask subplot
        axs[4].plot(self.t, segments_mask.astype(int), color='tab:green', linewidth=1)
        axs[4].set_ylabel('is segment')
        axs[4].set_yticks([False, True])
        axs[4].set_xlabel('t [s]')

        # add segments to all subplots
        for idx, (s, e) in enumerate(segments):
            # for x, y, z and absolute subplots
            for i in range(4):
                axs[i].axvspan(s, e, color='tab:green', alpha=0.15)

            # for mask subplot, also add label
            axs[4].axvspan(s, e, color='tab:green', alpha=0.3)
            axs[4].text((s + e) / 2, axs[4].get_ylim()[1] * 1 / 2, f'{idx}', ha='center', va='center', fontsize=20,
                        color='black', rotation=0,
                        bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', pad=2.0))

        return fig, axs

    def resample(self, target_freq: float) -> Self:
        # time vector
        n_samples_target = int(target_freq * self.total_time)
        res_t = np.linspace(self.t[0], self.total_time, n_samples_target)

        # spline interpolation of acceleration data
        spline_interpol = CubicSpline(self.t, self.data[:, [1, 2, 3, 4]])
        res_accel = spline_interpol(res_t)

        # combine time and acceleration data
        res_data = np.c_[res_t, res_accel]
        return AccelerationData(res_data)

    def segment(self, min_period: float = None,
                threshold: float = None) -> tuple[np.ndarray, np.ndarray]:
        if threshold is None:
            threshold = self.segment_threshold

        if min_period is None or min_period <= 0:
            min_period = 1.0

        min_samples: int = int(np.ceil(min_period * self.sampling_freq))

        segments_mask: np.ndarray = (self.absolute >= threshold)

        # binary closing (to close gaps smaller than min_period)
        kernel = np.ones(min_samples, dtype=np.bool)
        closed_mask = np.convolve(segments_mask, kernel, mode="same") > 0
        segments_mask = segments_mask | closed_mask

        diff = np.diff(segments_mask.astype(np.bool), prepend=0, append=0)
        start_indices = np.where(diff == 1)[0]
        end_indices = np.where(diff == -1)[0]

        segments: list[tuple[np.float64, np.float64]] = []
        for start, end in zip(start_indices, end_indices):
            segment_size = end - start
            if segment_size >= min_samples:
                segments.append((np.float64(self.t[start]), np.float64(self.t[end - 1])))
            else:
                segments_mask[start:end] = np.bool_(False)

        return np.array(segments, dtype=np.float64), segments_mask

    def absolute_percentile(self, percentile: float) -> np.float64:
        return np.float64(np.percentile(self.absolute, percentile))