"""
Validation module -- schema checks and data quality reports.
"""

from typing import Optional

import pandas as pd
from loguru import logger


class DataValidator:
    """Validates DataFrames against schemas and quality thresholds."""

    # ------------------------------------------------------------------ #
    #  Null checks
    # ------------------------------------------------------------------ #
    @staticmethod
    def check_nulls(df: pd.DataFrame, max_pct: float = 5.0) -> dict:
        """
        Check that no column exceeds *max_pct* missing values.

        Parameters
        ----------
        df : pd.DataFrame
        max_pct : float
            Maximum allowable percentage of nulls per column.

        Returns
        -------
        dict
            ``{"passed": bool, "details": {col: {"null_pct": ..., "passed": ...}}}``
        """
        details = {}
        all_passed = True
        for col in df.columns:
            pct = 100.0 * df[col].isnull().sum() / len(df)
            col_pass = pct <= max_pct
            if not col_pass:
                all_passed = False
                logger.warning("  NULL check FAILED for '{}': {:.2f}% > {:.2f}%", col, pct, max_pct)
            details[col] = {"null_pct": round(pct, 2), "passed": col_pass}

        result = {"passed": all_passed, "details": details}
        logger.info("  NULL check overall: {}", "PASSED" if all_passed else "FAILED")
        return result

    # ------------------------------------------------------------------ #
    #  Schema checks
    # ------------------------------------------------------------------ #
    @staticmethod
    def check_schema(
        df: pd.DataFrame,
        expected_schema: dict[str, str],
    ) -> dict:
        """
        Validate column presence and (optionally) dtype compatibility.

        Parameters
        ----------
        df : pd.DataFrame
        expected_schema : dict[str, str]
            ``{column_name: expected_dtype_string}``
            Use ``"any"`` to accept any dtype.

        Returns
        -------
        dict
            ``{"passed": bool, "missing_cols": [...], "dtype_mismatches": {...}}``
        """
        missing_cols = [c for c in expected_schema if c not in df.columns]
        dtype_mismatches = {}

        for col, expected in expected_schema.items():
            if col in missing_cols:
                continue
            if expected == "any":
                continue
            actual = str(df[col].dtype)
            # Flexible matching: "float" matches "float64", "int" matches "int64", etc.
            if expected not in actual and actual not in expected:
                dtype_mismatches[col] = {"expected": expected, "actual": actual}

        passed = len(missing_cols) == 0 and len(dtype_mismatches) == 0

        if missing_cols:
            logger.warning("  Schema check: missing columns {}", missing_cols)
        if dtype_mismatches:
            logger.warning("  Schema check: dtype mismatches {}", dtype_mismatches)
        logger.info("  Schema check overall: {}", "PASSED" if passed else "FAILED")

        return {
            "passed": passed,
            "missing_cols": missing_cols,
            "dtype_mismatches": dtype_mismatches,
        }

    # ------------------------------------------------------------------ #
    #  Quality report
    # ------------------------------------------------------------------ #
    @staticmethod
    def generate_quality_report(
        df: pd.DataFrame,
        name: Optional[str] = None,
    ) -> dict:
        """
        Produce a comprehensive quality report for *df*.

        Parameters
        ----------
        df : pd.DataFrame
        name : str, optional
            Identifier for the dataset.

        Returns
        -------
        dict
            Quality metrics including completeness, uniqueness, and
            a composite quality score (0--100).
        """
        n_rows, n_cols = df.shape
        total_cells = n_rows * n_cols
        total_missing = int(df.isnull().sum().sum())
        total_duplicates = int(df.duplicated().sum())

        completeness = 100.0 * (1 - total_missing / total_cells) if total_cells > 0 else 100.0
        uniqueness = 100.0 * (1 - total_duplicates / n_rows) if n_rows > 0 else 100.0

        # Per-column completeness
        col_completeness = {
            col: round(100.0 * (1 - df[col].isnull().sum() / n_rows), 2)
            for col in df.columns
        }

        # Composite quality score (weighted average)
        quality_score = round(0.6 * completeness + 0.4 * uniqueness, 2)

        report = {
            "dataset": name or "unknown",
            "rows": n_rows,
            "columns": n_cols,
            "completeness_pct": round(completeness, 2),
            "uniqueness_pct": round(uniqueness, 2),
            "quality_score": quality_score,
            "total_missing": total_missing,
            "total_duplicates": total_duplicates,
            "column_completeness": col_completeness,
        }

        logger.info(
            "  Quality report for '{}': score={}, completeness={:.1f}%, uniqueness={:.1f}%",
            report["dataset"],
            quality_score,
            completeness,
            uniqueness,
        )
        return report
