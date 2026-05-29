# DSP Photon Timing - Thought Process

## 1. Safe Data Loading

The timestamp files store values as `np.uint64`. That is fine for raw storage, but it becomes a problem as soon as we subtract one timestamp from another. If `C1 > C2`, unsigned subtraction can underflow and wrap around to a huge positive number.

To avoid that, the loader converts timestamps to `np.int64` immediately after reading the binary file. That preserves negative time differences, which are physically meaningful here because they simply mean the photon arrived earlier on the second channel.

## 2. Fast Windowed Correlation

To estimate the optical path difference, we need the dominant delay between two channels, usually written as $\Delta t$. A naive double loop over all photons in `C1` and `C2` would be $O(N^2)$ and painfully slow.

Instead, the analysis uses `numpy.searchsorted` to find only the photons in `C2` that fall inside a chosen time window around each photon in `C1`. That reduces the search space dramatically and keeps the script practical for large datasets.

## 3. Peak Detection With Smoothing

After we collect the time differences, we place them into a histogram. This shows where the delays cluster. The challenge is that real photon data is noisy:

- too many bins makes the histogram jagged and spiky,
- too few bins hides the true peak,
- random counting noise can create false local maxima.

To make the dominant delay easier to detect, the code builds a fairly fine histogram and then applies a Gaussian filter. That smoothing step suppresses high-frequency noise while keeping the center of the true peak intact.

### Why the Gaussian filter matters

Without smoothing, `np.argmax()` could lock onto a random spike instead of the actual delay peak. The Gaussian filter softens those accidental spikes so the tallest point of the smoothed curve is a better estimate of the real optical delay.

## 4. Turning Delay Into Distance

Once the best delay estimate is found, the extra optical path length can be calculated from the speed of light in the fiber.

$$
v = \frac{c}{n}
$$

$$
d = v \cdot \Delta t
$$

Here, `n` is the refractive index of the cable, `c` is the speed of light in vacuum, and `\Delta t` is the measured delay in seconds.

## 5. C1-C2 and C1-C3 Comparison

The script runs the same correlation workflow twice:

- once for `C1` vs `C2`,
- once for `C1` vs `C3`.

Comparing the two recovered distances makes it easier to see whether the channels agree and whether one path has an extra length difference relative to the other.

## 6. Periodicity Study

The third graph is different from the correlation plots. It is not cross-channel delay analysis. Instead, it looks at the time between consecutive photon arrivals on a single channel using `np.diff()`.

That is a standard way to estimate the pulse repetition period of the laser. If the source is periodic, the histogram of inter-arrival times should show a dominant peak near the pulse period `T`, with possible weaker peaks near `2T`, `3T`, and so on.

The plot uses a logarithmic y-axis because photon arrival counts can vary by a lot. The log scale makes the smaller harmonics and the peak width easier to see.

## What The Three Graphs Mean

### Graph 1: C1-C2 Correlation

This graph shows the histogram of time differences between channel `C1` and channel `C2`. The tallest smoothed peak is the most likely delay between the two channels, which is then converted into an extra path length.

### Graph 2: C1-C3 Correlation

This graph does the same analysis for `C1` and `C3`. It is useful for comparing the second path against the first one and checking whether the delay is consistent.

### Graph 3: C1 Periodicity

This graph shows the spacing between consecutive photons on `C1`. It is used to estimate the pulse period of the laser rather than the delay between two channels.

## Summary

The workflow is:

1. load the timestamps safely as signed integers,
2. find pairwise delays within a time window,
3. smooth the histogram to identify the strongest peak,
4. convert the delay into a path length,
5. inspect the single-channel spacing to estimate periodicity.
