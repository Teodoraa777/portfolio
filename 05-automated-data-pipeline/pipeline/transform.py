"""
Transform module -- data cleaning and standardization operations.
"""

from typing import Optional

import numpy as np
import pandas as pd
from loguru import logger


class DataTransformer:
    """Applies cleaning and transformation rules to DataFrames."""

    # ------------------------------------------------------------------ #
    #  Date standardization
    # ------------------------------------------------------------------ #
    @staticmethod
    def standardize_dates(
        df: pd.DataFrame,
        cols: list[str],
        target_format: str = "%Y-%m-%d",
    ) -> pd.DataFrame:
        """
        Parse dates in *cols* from mixed formats and rewrite them in
        *target_format*.  Unparseable values become NaT.

        Parameters
        ----------
        df : pd.DataFrame
        cols : list[str]
            Column names containing date strings.
        target_format : str
            Output strftime format (default ISO 8601).

        Returns
        -------
        pd.DataFrame
        """
        df = df.copy()
        for col in cols:
            if col not in df.columns:
                logger.warning("Column '{}' not found -- skipping date standardization", col)
                continue
            original_nulls = df[col].isnull().sum()
            # Try multiple common formats via dayfirst permutations
            parsed = pd.to_datetime(df[col], infer_datetime_format=True, errors="coerce")
            df[col] = parsed.dt.strftime(target_format)
            # Replace NaT-formatted strings back to NaN
            df[col] = df[col].replace("NaT", np.nan)
            new_nulls = df[col].isnull().sum()
            logger.info(
                "  Dates '{}': parsed successfully, {} unparseable values",
                col,
                new_nulls - original_nulls,
            )
        return df

    # ------------------------------------------------------------------ #
    #  Currency cleaning
    # ------------------------------------------------------------------ #
    @staticmethod
    def clean_currency(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
        """
        Strip currency symbols ($), commas, and whitespace from *cols*
        and convert to float.

        Parameters
        ----------
        df : pd.DataFrame
        cols : list[str]

        Returns
        -------
        pd.DataFrame
        """
        df = df.copy()
        for col in cols:
            if col not in df.columns:
                logger.warning("Column '{}' not found -- skipping currency cleaning", col)
                continue
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(r"[\$,\s]", "", regex=True)
                .replace("nan", np.nan)
            )
            df[col] = pd.to_numeric(df[col], errors="coerce")
            logger.info("  Currency '{}': converted to numeric", col)
        return df

    # ------------------------------------------------------------------ #
    #  Deduplication
    # ------------------------------------------------------------------ #
    @staticmethod
    def remove_duplicates(
        df: pd.DataFrame,
        subset: Optional[list[str]] = None,
        keep: str = "first",
    ) -> pd.DataFrame:
        """
        Remove duplicate rows.

        Parameters
        ----------
        df : pd.DataFrame
        subset : list[str] or None
            Columns to consider for identifying duplicates.
        keep : str
            Which duplicate to keep ('first', 'last', False).

        Returns
        -------
        pd.DataFrame
        """
        before = len(df)
        df = df.drop_duplicates(subset=subset, keep=keep).reset_index(drop=True)
        removed = before - len(df)
        logger.info("  Duplicates removed: {} (from {} to {} rows)", removed, before, len(df))
        return df

    # ------------------------------------------------------------------ #
    #  Missing-value handling
    # ------------------------------------------------------------------ #
    @staticmethod
    def handle_missing(
        df: pd.DataFrame,
        strategy: str = "drop",
        fill_value: object = None,
        fill_map: Optional[dict] = None,
    ) -> pd.DataFrame:
        """
        Handle missing values.

        Parameters
        ----------
        df : pd.DataFrame
        strategy : str
            One of 'drop', 'fill', 'fill_map', 'ffill', 'bfill', 'interpolate'.
        fill_value : object
            Scalar value used when strategy='fill'.
        fill_map : dict
            Column-to-value mapping used when strategy='fill_map'.

        Returns
        -------
        pd.DataFrame
        """
        before = df.isnull().sum().sum()
        df = df.copy()

        if strategy == "drop":
            df = df.dropna().reset_index(drop=True)
        elif strategy == "fill":
            df = df.fillna(fill_value)
        elif strategy == "fill_map":
            if fill_map is None:
                raise ValueError("fill_map must be provided when strategy='fill_map'")
            df = df.fillna(fill_map)
        elif strategy == "ffill":
            df = df.ffill()
        elif strategy == "bfill":
            df = df.bfill()
        elif strategy == "interpolate":
            numeric_cols = df.select_dtypes(include="number").columns
            df[numeric_cols] = df[numeric_cols].interpolate()
        else:
            raise ValueError(f"Unknown strategy: {strategy}")

        after = df.isnull().sum().sum()
        logger.info("  Missing values: {} -> {} (strategy={})", before, after, strategy)
        return df

    # ------------------------------------------------------------------ #
    #  Range validation
    # ------------------------------------------------------------------ #
    @staticmethod
    def validate_ranges(
        df: pd.DataFrame,
        rules: dict[str, dict],
    ) -> pd.DataFrame:
        """
        Clamp or nullify values outside allowed ranges.

        Parameters
        ----------
        df : pd.DataFrame
        rules : dict
            ``{col: {"min": ..., "max": ..., "action": "clip"|"nullify"}}``

        Returns
        -------
        pd.DataFrame
        """
        df = df.copy()
        for col, rule in rules.items():
            if col not in df.columns:
                logger.warning("Column '{}' not found -- skipping range validation", col)
                continue

            lo = rule.get("min", None)
            hi = rule.get("max", None)
            action = rule.get("action", "clip")

            violating = pd.Series(False, index=df.index)
            if lo is not None:
                violating |= df[col] < lo
            if hi is not None:
                violating |= df[col] > hi

            n_violations = violating.sum()

            if action == "clip":
                if lo is not None:
                    df.loc[df[col] < lo, col] = lo
                if hi is not None:
                    df.loc[df[col] > hi, col] = hi
            elif action == "nullify":
                df.loc[violating, col] = np.nan
            else:
                raise ValueError(f"Unknown action '{action}' for column '{col}'")

            logger.info("  Range '{}': {} violations handled (action={})", col, n_violations, action)
        return df

    # ------------------------------------------------------------------ #
    #  Text standardization
    # ------------------------------------------------------------------ #
    @staticmethod
    def standardize_text(
        df: pd.DataFrame,
        cols: list[str],
        case: str = "title",
    ) -> pd.DataFrame:
        """
        Strip whitespace and normalize casing for text columns.

        Parameters
        ----------
        df : pd.DataFrame
        cols : list[str]
        case : str
            'title', 'lower', 'upper'.

        Returns
        -------
        pd.DataFrame
        """
        df = df.copy()
        for col in cols:
            if col not in df.columns:
                logger.warning("Column '{}' not found -- skipping text standardization", col)
                continue
            s = df[col].astype(str).str.strip()
            if case == "title":
                s = s.str.title()
            elif case == "lower":
                s = s.str.lower()
            elif case == "upper":
                s = s.str.upper()
            # Restore NaN
            s = s.replace("Nan", np.nan).replace("nan", np.nan).replace("NAN", np.nan)
            df[col] = s
            logger.info("  Text '{}': stripped + {} case", col, case)
        return df
