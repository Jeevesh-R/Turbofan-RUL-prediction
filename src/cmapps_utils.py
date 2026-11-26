from pathlib import Path
from typing import Iterable

import pandas as pd


CMAPSS_COLUMNS = (
    ["unit", "cycle", "setting_1", "setting_2", "setting_3"]
    + [f"sensor_{i}" for i in range(1, 22)]
)


def find_project_root(start: Path | None = None) -> Path:
    """Find the repository root from the repository or notebooks directory."""
    start = Path.cwd() if start is None else Path(start)
    candidates = [start, *start.parents]
    for candidate in candidates:
        if (candidate / "data" / "raw").is_dir():
            return candidate
    raise FileNotFoundError(
        "Could not locate the C-MAPSS project root containing data/raw."
    )


def load_fd_dataset(
    subset: str = "FD001",
    project_root: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load a C-MAPSS train, test, and test-RUL text dataset."""
    root = find_project_root(project_root)
    raw_dir = root / "data" / "raw"
    required = {
        "train": raw_dir / f"train_{subset}.txt",
        "test": raw_dir / f"test_{subset}.txt",
        "rul": raw_dir / f"RUL_{subset}.txt",
    }
    missing = [str(path) for path in required.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing C-MAPSS files: {', '.join(missing)}")

    train = pd.read_csv(
        required["train"], sep=r"\s+", header=None, names=CMAPSS_COLUMNS
    )
    test = pd.read_csv(
        required["test"], sep=r"\s+", header=None, names=CMAPSS_COLUMNS
    )
    rul = pd.read_csv(
        required["rul"], sep=r"\s+", header=None, names=["RUL"]
    )
    return train, test, rul


def add_training_targets(
    train: pd.DataFrame,
    rul_cap: int | None = None,
) -> pd.DataFrame:
    """Add life ratio and row-level RUL to a complete training trajectory."""
    result = train.copy()
    max_cycle = result.groupby("unit")["cycle"].transform("max")
    result["life_ratio"] = result["cycle"] / max_cycle
    result["RUL"] = max_cycle - result["cycle"]
    if rul_cap is not None:
        result["RUL_capped"] = result["RUL"].clip(upper=rul_cap)
    return result


def add_test_rul(
    test: pd.DataFrame,
    rul: pd.DataFrame,
    rul_cap: int | None = None,
) -> pd.DataFrame:
    """Map each test RUL endpoint label to all cycles for that engine."""
    result = test.copy()
    units = sorted(result["unit"].unique())
    if len(units) != len(rul):
        raise ValueError(
            "The number of test engines must match the number of RUL labels."
        )

    rul_by_unit = pd.Series(rul["RUL"].to_numpy(), index=units)
    max_test_cycle = result.groupby("unit")["cycle"].transform("max")
    result["RUL"] = result["unit"].map(rul_by_unit) + max_test_cycle - result["cycle"]
    if rul_cap is not None:
        result["RUL_capped"] = result["RUL"].clip(upper=rul_cap)
    return result


def excluded_constant_sensors() -> list[str]:
    """Return the sensor columns identified as constant in the current FD001 study."""
    return [
        "sensor_1",
        "sensor_5",
        "sensor_10",
        "sensor_16",
        "sensor_18",
        "sensor_19",
    ]


def model_features(columns: Iterable[str]) -> list[str]:
    """Return model inputs while preventing targets and IDs from being included."""
    excluded = set(excluded_constant_sensors()) | {
        "unit",
        "life_ratio",
        "RUL",
        "RUL_capped",
    }
    return [column for column in columns if column not in excluded]
