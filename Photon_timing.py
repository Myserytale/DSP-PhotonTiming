import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

def load_timestamps(filepath):
    # Define the struct format based on your docx file
    dtype = np.dtype([("timestamp", np.uint64), ("refIndex", np.uint64)])
    data = np.fromfile(filepath, dtype=dtype)
    
    # Extract only timestamps and cast to int64 to prevent underflow during subtraction
    return data['timestamp'].astype(np.int64)

# Load the arrays
c1 = load_timestamps("timestamps_C1.bin")
c2 = load_timestamps("timestamps_C2.bin")
c3 = load_timestamps("timestamps_C3.bin")


def get_time_differences(t1_array, t2_array, window_ps=500000):
    """
    Calculates t2 - t1 for all pairs within a +/- window_ps range.
    window_ps: The search window in picoseconds (e.g., 500,000 ps = 500 ns).
    """
    diffs = []
    
    # searchsorted requires the target array to be sorted
    # Find the start and end indices in t2 for the window around each t1
    left_indices = np.searchsorted(t2_array, t1_array - window_ps, side='left')
    right_indices = np.searchsorted(t2_array, t1_array + window_ps, side='right')
    
    # Extract the differences for valid pairs
    for i in range(len(t1_array)):
        start_idx = left_indices[i]
        end_idx = right_indices[i]
        
        if start_idx < end_idx:
            # Get the matching timestamps in C2 and calculate the difference
            matches = t2_array[start_idx:end_idx]
            diffs.extend(matches - t1_array[i])
            
    return np.array(diffs)

# Calculate the raw differences for C1-C2 (and later do the same for C1-C3)
# You may need to adjust the window_ps depending on how long the optical cable is
diffs_c1_c2 = get_time_differences(c1, c2, window_ps=1000000)


def find_sharpest_peak(differences, bin_width_ps=50, smooth_sigma=3):
    """
    Creates a histogram and applies a Gaussian filter to find the true peak.
    """
    # 1. Define bins dynamically based on the data range
    min_val, max_val = differences.min(), differences.max()
    bins = np.arange(min_val, max_val + bin_width_ps, bin_width_ps)
    
    # 2. Create the raw histogram
    counts, bin_edges = np.histogram(differences, bins=bins)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    # 3. Apply a Gaussian filter to smooth the noise and sharpen the dominant peak
    smoothed_counts = gaussian_filter1d(counts, sigma=smooth_sigma)
    
    # 4. Programmatically find the highest peak
    peak_index = np.argmax(smoothed_counts)
    delta_t = bin_centers[peak_index]
    
    # --- Visualization ---
    plt.figure(figsize=(10, 5))
    # Plot raw data lightly in the background
    plt.plot(bin_centers, counts, alpha=0.3, label='Raw Histogram', color='gray')
    # Plot smoothed data prominently
    plt.plot(bin_centers, smoothed_counts, label='Filtered Signal', color='red', linewidth=2)
    plt.axvline(delta_t, color='blue', linestyle='--', label=f'Peak $\Delta t$ = {delta_t:.0f} ps')
    
    plt.title("Time Delay Correlation")
    plt.xlabel("Time Difference (ps)")
    plt.ylabel("Photon Coincidences")
    plt.legend()
    plt.xlim(delta_t - 5000, delta_t + 5000) # Zoom in around the peak
    plt.grid(True)
    plt.show()
    
    return delta_t

# Execute the peak finding
dt_c1_c2 = find_sharpest_peak(diffs_c1_c2, bin_width_ps=10, smooth_sigma=5)


def calculate_extra_path(delta_t_ps, refractive_index=1.6):
    # Constants
    c = 299792458  # Speed of light in vacuum (m/s)
    
    # Speed of light in the optical cable (v = c/n)
    v_cable = c / refractive_index
    
    # Convert delta_t from picoseconds to seconds
    delta_t_seconds = delta_t_ps * 1e-12
    
    # Calculate extra distance in meters
    distance_meters = v_cable * delta_t_seconds
    return distance_meters

distance_c1_c2 = calculate_extra_path(dt_c1_c2)
print(f"Extra optical path for C1-C2: {distance_c1_c2:.4f} meters")


print("\n--- Processing C1-C3 ---")
# Calculate the raw differences for C1-C3
diffs_c1_c3 = get_time_differences(c1, c3, window_ps=1000000)

# Extract the peak and plot the filtered signal
dt_c1_c3 = find_sharpest_peak(diffs_c1_c3, bin_width_ps=10, smooth_sigma=5)

# Calculate the distance
distance_c1_c3 = calculate_extra_path(dt_c1_c3)

print(f"Extra optical path for C1-C3: {distance_c1_c3:.4f} meters")

# Compare the two paths
print("\n--- Summary ---")
print(f"Distance C1-C2: {distance_c1_c2:.4f} meters")
print(f"Distance C1-C3: {distance_c1_c3:.4f} meters")
print(f"Difference between paths: {abs(distance_c1_c2 - distance_c1_c3):.4f} meters")


def study_periodicity(t_array, title="C1 Periodicity"):
    """
    Studies the periodicity by analyzing the time between consecutive photon arrivals.
    """
    print(f"\n--- Studying Periodicity for {title} ---")
    
    # Calculate time between consecutive photons
    d_times = np.diff(t_array)
    
    # Filter out 0 (simultaneous arrivals/noise) and extremely long gaps
    # 100,000 ps (100 ns) is usually a good cutoff to see the first few periods of a laser
    cutoff_ps = 100000 
    filtered_d = d_times[(d_times > 0) & (d_times < cutoff_ps)]
    
    # Create the histogram
    plt.figure(figsize=(10, 5))
    
    # 100 to 200 bins is usually the sweet spot for inter-arrival histograms
    counts, bins, _ = plt.hist(filtered_d, bins=150, color='purple', alpha=0.7)
    
    # Setting the y-axis to logarithmic scale is crucial here 
    # to see the width of the spectral peak and any harmonics
    plt.yscale('log') 
    
    plt.title(f"{title} - Inter-arrival Times (Log Scale)")
    plt.xlabel("Time Difference between consecutive photons (ps)")
    plt.ylabel("Counts")
    plt.grid(True, alpha=0.3)
    plt.show()
    
    # Find the dominant spectral peak (the period of the laser)
    peak_bin_idx = np.argmax(counts)
    period_ps = (bins[peak_bin_idx] + bins[peak_bin_idx+1]) / 2
    
    print(f"Dominant spectral peak position (Period): ~{period_ps:.0f} ps")
    
    # Convert period in ps to frequency in MHz (f = 1/T)
    if period_ps > 0:
        freq_mhz = (1 / (period_ps * 1e-12)) / 1e6
        print(f"Calculated Frequency: ~{freq_mhz:.2f} MHz")

# Execute periodicity study on the primary channel
study_periodicity(c1, "C1")
