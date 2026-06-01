import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import gaussian_filter1d

from analysis_models import PairAnalysisResult


class PhotonTimingAnalyzer:
    def __init__(
        self,
        window_ps: int = 1_000_000,
        bin_width_ps: int = 10,
        smooth_sigma: float = 5,
        refractive_index: float = 1.6,
    ) -> None:
        self.window_ps = window_ps
        self.bin_width_ps = bin_width_ps
        self.smooth_sigma = smooth_sigma
        self.refractive_index = refractive_index

    def get_time_differences(
        self,
        t1_array: np.ndarray,
        t2_array: np.ndarray,
        window_ps: int | None = None,
    ) -> np.ndarray:
        """Calculate t2 - t1 for all pairs within a +/- window."""
        search_window_ps = self.window_ps if window_ps is None else window_ps
        diffs: list[np.ndarray] = []

        left_indices = np.searchsorted(t2_array, t1_array - search_window_ps, side="left")
        right_indices = np.searchsorted(t2_array, t1_array + search_window_ps, side="right")

        for index in range(len(t1_array)):
            start_idx = left_indices[index]
            end_idx = right_indices[index]

            if start_idx < end_idx:
                matches = t2_array[start_idx:end_idx]
                diffs.append(matches - t1_array[index])

        if not diffs:
            return np.array([], dtype=np.int64)

        return np.concatenate(diffs)

    def find_sharpest_peak(
        self,
        differences: np.ndarray,
        title: str = "Time Delay Correlation",
        plot: bool = True,
    ) -> float:
        """Create a histogram, smooth it, and return the strongest peak."""
        if differences.size == 0:
            raise ValueError("No differences were found for peak analysis")

        min_val, max_val = differences.min(), differences.max()
        bins = np.arange(min_val, max_val + self.bin_width_ps, self.bin_width_ps)
        counts, bin_edges = np.histogram(differences, bins=bins)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

        smoothed_counts = gaussian_filter1d(counts, sigma=self.smooth_sigma)
        peak_index = int(np.argmax(smoothed_counts))
        delta_t = float(bin_centers[peak_index])

        if plot:
            plt.figure(figsize=(10, 5))
            plt.plot(bin_centers, counts, alpha=0.3, label="Raw Histogram", color="gray")
            plt.plot(bin_centers, smoothed_counts, label="Filtered Signal", color="red", linewidth=2)
            plt.axvline(delta_t, color="blue", linestyle="--", label=f"Peak $\\Delta t$ = {delta_t:.0f} ps")
            plt.title(title)
            plt.xlabel("Time Difference (ps)")
            plt.ylabel("Photon Coincidences")
            plt.legend()
            plt.xlim(delta_t - 5000, delta_t + 5000)
            plt.grid(True)
            plt.show()

        return delta_t

    def calculate_extra_path(self, delta_t_ps: float, refractive_index: float | None = None) -> float:
        speed_of_light_m_s = 299792458
        index = self.refractive_index if refractive_index is None else refractive_index
        v_cable = speed_of_light_m_s / index
        delta_t_seconds = delta_t_ps * 1e-12
        return v_cable * delta_t_seconds

    def analyze_pair(self, label: str, t1_array: np.ndarray, t2_array: np.ndarray) -> PairAnalysisResult:
        differences = self.get_time_differences(t1_array, t2_array)
        delta_t_ps = self.find_sharpest_peak(differences, title=f"Time Delay Correlation - {label}")
        extra_path_m = self.calculate_extra_path(delta_t_ps)
        return PairAnalysisResult(label=label, delta_t_ps=delta_t_ps, extra_path_m=extra_path_m)

    def study_periodicity(self, t_array: np.ndarray, title: str = "C1 Periodicity") -> tuple[float, float]:
        """Study periodicity by analyzing the time between consecutive photon arrivals."""
        print(f"\n--- Studying Periodicity for {title} ---")

        d_times = np.diff(t_array)
        positive_d = d_times[d_times > 0]

        if positive_d.size == 0:
            raise ValueError(f"No positive inter-arrival times found for {title}")

        cutoff_ps = 100000
        filtered_d = positive_d[positive_d < cutoff_ps]

        if filtered_d.size == 0:
            filtered_d = positive_d
            print(
                f"No inter-arrival times fell below {cutoff_ps} ps, "
                "so the plot now uses all positive gaps."
            )

        plt.figure(figsize=(10, 5))
        counts, bins, _ = plt.hist(filtered_d, bins=150, color="purple", alpha=0.7)
        plt.yscale("log")
        plt.title(f"{title} - Inter-arrival Times (Log Scale)")
        plt.xlabel("Time Difference between consecutive photons (ps)")
        plt.ylabel("Counts")
        plt.grid(True, alpha=0.3)
        plt.show()

        peak_bin_idx = int(np.argmax(counts))
        period_ps = (bins[peak_bin_idx] + bins[peak_bin_idx + 1]) / 2

        print(f"Dominant spectral peak position (Period): ~{period_ps:.0f} ps")

        if period_ps > 0:
            freq_mhz = (1 / (period_ps * 1e-12)) / 1e6
            print(f"Calculated Frequency: ~{freq_mhz:.2f} MHz")
        else:
            freq_mhz = 0.0

        return period_ps, freq_mhz