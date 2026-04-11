"""
Load module -- write cleaned DataFrames to CSV and generate summary reports.
"""

import json
from pathlib import Path
from typing import Union

import pandas as pd
from loguru import logger


class DataLoader:
    """Persists cleaned data and produces quality summaries."""

    def __init__(self, output_dir: Union[str, Path] = "data/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def to_csv(
        self,
        df: pd.DataFrame,
        name: str,
        output_dir: Union[str, Path, None] = None,
        index: bool = False,
    ) -> Path:
        """
        Save a DataFrame to CSV.

        Parameters
        ----------
        df : pd.DataFrame
        name : str
            Filename (without extension).
        output_dir : str, Path, or None
            Override the default output directory.
        index : bool
            Whether to include the DataFrame index.

        Returns
        -------
        Path
            Path to the written file.
        """
        dest = Path(output_dir) if output_dir else self.output_dir
        dest.mkdir(parents=True, exist_ok=True)
        filepath = dest / f"{name}.csv"
        df.to_csv(filepath, index=index)
        logger.info("Saved {} ({} rows) -> {}", name, len(df), filepath)
        return filepath

    def generate_summary(self, df: pd.DataFrame, name: str) -> dict:
        """
        Generate a data-quality summary for *df* and save as JSON.

        Parameters
        ----------
        df : pd.DataFrame
        name : str
            Dataset identifier.

        Returns
        -------
        dict
            Summary statistics.
        """
        summary = {
            "dataset": name,
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "column_names": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing_values": {col: int(v) for col, v in df.isnull().sum().items()},
            "total_missing": int(df.isnull().sum().sum()),
            "missing_pct": round(100.0 * df.isnull().sum().sum() / df.size, 2),
            "duplicated_rows": int(df.duplicated().sum()),
            "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1_048_576, 3),
        }

        # Numeric column statistics
        numeric_stats = {}
        for col in df.select_dtypes(include="number").columns:
            numeric_stats[col] = {
                "min": float(df[col].min()) if not df[col].isnull().all() else None,
                "max": float(df[col].max()) if not df[col].isnull().all() else None,
                "mean": round(float(df[col].mean()), 4) if not df[col].isnull().all() else None,
                "std": round(float(df[col].std()), 4) if not df[col].isnull().all() else None,
            }
        summary["numeric_stats"] = numeric_stats

        # Save JSON report
        report_path = self.output_dir / f"{name}_summary.json"
        with open(report_path, "w") as f:
            json.dump(summary, f, indent=2)
        logger.info("Summary report saved -> {}", report_path)

        return summary
