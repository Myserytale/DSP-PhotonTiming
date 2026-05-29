# DSP-PhotonTiming

This project analyzes photon timing correlations and inter-arrival periodicity from binary timestamp captures.

The main script is now organized around two classes:

- `TimestampRepository` loads the binary timestamp streams from disk.
- `PhotonTimingAnalyzer` performs pairwise delay analysis, peak finding, path estimation, and periodicity study.

The code is split across:

- `Photon_timing.py` as the backwards-compatible entrypoint
- `app.py` as the orchestrator
- `timestamp_repository.py` for file loading
- `photon_timing_analyzer.py` for the analysis logic
- `analysis_models.py` for shared result types

Run the analysis from the project directory with:

```bash
python Photon_timing.py
```
