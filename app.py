from pathlib import Path

from photon_timing_analyzer import PhotonTimingAnalyzer
from timestamp_repository import TimestampRepository


def main() -> None:
    repository = TimestampRepository(Path(__file__).resolve().parent)
    analyzer = PhotonTimingAnalyzer()

    c1 = repository.load("timestamps_C1.bin")
    c2 = repository.load("timestamps_C2.bin")
    c3 = repository.load("timestamps_C3.bin")

    result_c1_c2 = analyzer.analyze_pair("C1-C2", c1, c2)
    print(f"Extra optical path for {result_c1_c2.label}: {result_c1_c2.extra_path_m:.4f} meters")

    print("\n--- Processing C1-C3 ---")
    result_c1_c3 = analyzer.analyze_pair("C1-C3", c1, c3)
    print(f"Extra optical path for {result_c1_c3.label}: {result_c1_c3.extra_path_m:.4f} meters")
    print(f"The calculated extra optical path for C3 relative to C1 is {result_c1_c3.extra_path_m:.4f} meters.")

    print("\n--- Summary ---")
    print(f"Distance C1-C2: {result_c1_c2.extra_path_m:.4f} meters")
    print(f"Distance C1-C3: {result_c1_c3.extra_path_m:.4f} meters")
    print(f"Difference between paths: {abs(result_c1_c2.extra_path_m - result_c1_c3.extra_path_m):.4f} meters")

    print("\n--- Absolute Length Measurement (Hypothetical) ---")
    print("To measure the absolute length of C1, we would need a reference channel (e.g., C0) connected directly to the laser trigger.")
    try:
        c0 = repository.load("timestamps_C0.bin")
        result_c0_c1 = analyzer.analyze_pair("C0-C1 (Absolute C1 Length)", c0, c1)
        print(f"Absolute Length of C1: {result_c0_c1.extra_path_m:.4f} meters")
    except FileNotFoundError:
        print("Note: 'timestamps_C0.bin' not found. Cannot calculate absolute length of C1 without emission timestamps.")

    print("\n--- Periodicity Analysis ---")
    period_ps, freq_mhz = analyzer.study_periodicity(c1, "C1")
    print(
        f"The exact position of the spectral peak occurred at {period_ps:.0f} ps, "
        f"indicating a fundamental laser frequency of approximately {freq_mhz:.2f} MHz."
    )


if __name__ == "__main__":
    main()