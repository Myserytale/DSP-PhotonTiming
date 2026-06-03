# Presentation Application Plan

## Goal
Autonomously design a visually appealing, substantially complete, and functional web-based presentation prototype using Vanilla HTML/CSS/JS with a "Dark Nord" aesthetic.

## Aesthetic & Theme
- **Theme:** Dark Nord
- **Background:** `#16191e` (Dark bluish gray)
- **Text:** `#eceff4` (Snow storm white) and `#d8dee9`
- **Accents:** `#88c0d0` (Frost blue) for highlights, `#81a1c1` for secondary highlights, and `#b48ead` (Purple) for code.
- **Typography:** Modern sans-serif (Inter, Roboto, or system-ui). Large, legible fonts suitable for presentations.
- **Visuals:** Procedurally generated CSS backgrounds (subtle radial gradients or patterns) to make the slides feel "alive" and polished. CSS transitions for smooth slide changes.

## Tech Stack
- **Web:** Vanilla HTML, CSS (Embedded for portability), and JavaScript (Embedded).

## Slide Content (Extracted from PDF/Python)
1.  **Title Slide:** Digital Signal Processing of Photon Arrival Times for Optical Path Measurement.
2.  **Introduction:** Objectives (measure time of flight, optical path lengths of C2 & C3 vs C1).
3.  **Theoretical Background:** Speed of Light in medium (v = c/n), refractive index (1.6), Photon Statistics & Timing Jitter.
4.  **Data Processing Challenges:** Handling binary `uint64` (preventing underflow with `int64`), Out-of-order timestamps (buffer flush artifacts).
5.  **Windowed Cross-Correlation:** Overcoming O(N^2) complexity using dynamic time windows and binary search (`numpy.searchsorted`).
6.  **Signal Optimization:** Raw histogram noise vs. Gaussian Filtering (low-pass spatial filter, sigma=5 bins) to extract the sharpest peak.
7.  **Results:** 
    - C1 vs C2: Delta t = 11,175 ps -> 2.0939 meters
    - C1 vs C3: Delta t = 9,895 ps -> 1.8540 meters
8.  **Periodicity Analysis:** Log-scale inter-arrival times. Dominant peak at 5,950,668 ps -> 0.17 MHz fundamental laser frequency.
9.  **Conclusion:** Summary of successful extractions.

## Implementation Details
- A single `presentation.html` file containing everything.
- Keyboard navigation (Arrow keys, Space) and click navigation.
- CSS flexbox/grid for centering content vertically and horizontally.
- Use styled HTML for simple equations to avoid external dependencies while keeping it robust.
