"""
Extract module -- reads raw CSV files into DataFrames.
"""

from pathlib import Path
from typing import Union

import pandas as pd
from loguru import logger


class DataExtractor:
    """Extracts data from CSV files with logging and basic diagnostics."""

    def __init__(self):
        self._files_read = 0

    @property
    def files_read(self) -> int:
        return self._files_read

    def extract_csv(
        self,
        path: Union[str, Path],
        encoding: str = "utf-8",
        **kwargs,
    ) -> pd.DataFrame:
        """
        Read a single CSV file into a DataFrame.

        Parameters
        ----------
        path : str or Path
            Path to the CSV file.
        encoding : str
            File encoding (default utf-8).
        **kwargs
            Additional keyword arguments forwarded to ``pd.read_csv``.

        Returns
        -------
        pd.DataFrame
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        logger.info("Extracting {}", path.name)
        df = pd.read_csv(path, encoding=encoding, **kwargs)
        self._files_read += 1

        logger.info(
            "  Loaded {} rows x {} cols from {}",
            len(df),
            len(df.columns),
            path.name,
        )
        logger.info(
            "  Missing values: {} ({:.1f}%)",
            df.isnull().sum().sum(),
            100.0 * df.isnull().sum().sum() / df.size,
        )
        return df

    def extract_multiple(
        self,
        paths: list[Union[str, Path]],
        encoding: str = "utf-8",
        **kwargs,
    ) -> dict[str, pd.DataFrame]:
        """
        Read multiple CSV files.

        Parameters
        ----------
        paths : list of str or Path
            Paths to CSV files.

        Returns
        -------
        dict[str, pd.DataFrame]
            Mapping of filename (stem) to DataFrame.
        """
        results: dict[str, pd.DataFrame] = {}
        for p in paths:
            p = Path(p)
            results[p.stem] = self.extract_csv(p, encoding=encoding, **kwargs)
        logger.info("Extracted {} files total", len(results))
        return results
