from pathlib import Path

import numpy as np


class TimestampRepository:
    def __init__(self, base_dir: str | Path) -> None:
        self.base_dir = Path(base_dir)

    def load(self, filename: str) -> np.ndarray:
        file_path = self.base_dir / filename
        dtype = np.dtype([("timestamp", np.uint64), ("refIndex", np.uint64)])
        data = np.fromfile(file_path, dtype=dtype)

        if data.size == 0:
            raise ValueError(f"No timestamp data found in {file_path}")

        return data["timestamp"].astype(np.int64)