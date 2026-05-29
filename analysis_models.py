from dataclasses import dataclass


@dataclass(slots=True)
class PairAnalysisResult:
    label: str
    delta_t_ps: float
    extra_path_m: float