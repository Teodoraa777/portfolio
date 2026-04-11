"""
Orchestrator -- ties Extract, Transform, Load, and Validate into a single
configurable pipeline with timing metrics.
"""

import time
from pathlib import Path
from typing import Optional, Union

import yaml
import pandas as pd
from loguru import logger

from pipeline.extract import DataExtractor
from pipeline.transform import DataTransformer
from pipeline.load import DataLoader
from pipeline.validators import DataValidator


class ETLPipeline:
    """
    Configurable ETL pipeline that reads settings from YAML.

    Parameters
    ----------
    config_path : str or Path
        Path to ``pipeline_config.yaml``.
    """

    def __init__(self, config_path: Union[str, Path] = "config/pipeline_config.yaml"):
        self.config_path = Path(config_path)
        with open(self.config_path) as f:
            self.config = yaml.safe_load(f)

        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.loader = DataLoader(output_dir=self.config.get("output_dir", "data/processed"))
        self.validator = DataValidator()

        self.timings: dict[str, float] = {}
        self.quality_reports: dict[str, dict] = {}

    # ------------------------------------------------------------------ #
    #  Public API
    # ------------------------------------------------------------------ #
    def run(self) -> dict:
        """
        Execute the full extract -> transform -> load pipeline.

        Returns
        -------
        dict
            ``{"timings": {...}, "quality_reports": {...}, "total_seconds": ...}``
        """
        logger.info("=" * 60)
        logger.info("ETL Pipeline starting")
        logger.info("=" * 60)

        pipeline_start = time.time()

        # --- EXTRACT -------------------------------------------------- #
        t0 = time.time()
        dataframes = self._extract()
        self.timings["extract"] = time.time() - t0
        logger.info("Extract phase: {:.2f}s", self.timings["extract"])

        # --- TRANSFORM ------------------------------------------------ #
        t0 = time.time()
        cleaned = self._transform(dataframes)
        self.timings["transform"] = time.time() - t0
        logger.info("Transform phase: {:.2f}s", self.timings["transform"])

        # --- VALIDATE ------------------------------------------------- #
        t0 = time.time()
        self._validate(cleaned)
        self.timings["validate"] = time.time() - t0
        logger.info("Validate phase: {:.2f}s", self.timings["validate"])

        # --- LOAD ----------------------------------------------------- #
        t0 = time.time()
        self._load(cleaned)
        self.timings["load"] = time.time() - t0
        logger.info("Load phase: {:.2f}s", self.timings["load"])

        total = time.time() - pipeline_start
        self.timings["total"] = total

        logger.info("=" * 60)
        logger.info("ETL Pipeline complete in {:.2f}s", total)
        for phase, dur in self.timings.items():
            logger.info("  {:<12s}: {:.2f}s", phase, dur)
        logger.info("=" * 60)

        return {
            "timings": self.timings,
            "quality_reports": self.quality_reports,
            "total_seconds": total,
        }

    # ------------------------------------------------------------------ #
    #  Internal phases
    # ------------------------------------------------------------------ #
    def _extract(self) -> dict[str, pd.DataFrame]:
        files = self.config.get("source_files", [])
        base = Path(self.config.get("data_dir", "data/raw"))
        paths = [base / f for f in files]
        return self.extractor.extract_multiple(paths)

    def _transform(self, dataframes: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
        transforms = self.config.get("transforms", {})
        cleaned: dict[str, pd.DataFrame] = {}

        for name, df in dataframes.items():
            logger.info("--- Transforming: {} ---", name)
            rules = transforms.get(name, {})

            # Deduplication
            dedup = rules.get("dedup_subset")
            if dedup:
                df = self.transformer.remove_duplicates(df, subset=dedup)

            # Date standardization
            date_cols = rules.get("date_columns", [])
            if date_cols:
                df = self.transformer.standardize_dates(df, date_cols)

            # Currency cleaning
            currency_cols = rules.get("currency_columns", [])
            if currency_cols:
                df = self.transformer.clean_currency(df, currency_cols)

            # Text standardization
            text_rules = rules.get("text_columns", {})
            if text_rules:
                for case_type, cols in text_rules.items():
                    df = self.transformer.standardize_text(df, cols, case=case_type)

            # Range validation
            ranges = rules.get("ranges", {})
            if ranges:
                df = self.transformer.validate_ranges(df, ranges)

            # Missing-value handling
            missing_strategy = rules.get("missing_strategy", "drop")
            fill_map = rules.get("fill_map")
            if missing_strategy == "fill_map" and fill_map:
                df = self.transformer.handle_missing(df, strategy="fill_map", fill_map=fill_map)
            else:
                df = self.transformer.handle_missing(df, strategy=missing_strategy)

            cleaned[name] = df

        return cleaned

    def _validate(self, cleaned: dict[str, pd.DataFrame]) -> None:
        schema_path = self.config.get("schema_path", "config/schema.yaml")
        try:
            with open(schema_path) as f:
                schemas = yaml.safe_load(f) or {}
        except FileNotFoundError:
            logger.warning("Schema file not found at {}; skipping schema validation", schema_path)
            schemas = {}

        for name, df in cleaned.items():
            logger.info("--- Validating: {} ---", name)
            self.validator.check_nulls(df, max_pct=self.config.get("max_null_pct", 5.0))
            expected = schemas.get(name, {})
            if expected:
                self.validator.check_schema(df, expected)
            report = self.validator.generate_quality_report(df, name=name)
            self.quality_reports[name] = report

    def _load(self, cleaned: dict[str, pd.DataFrame]) -> None:
        for name, df in cleaned.items():
            self.loader.to_csv(df, name + "_cleaned")
            self.loader.generate_summary(df, name + "_cleaned")


# -------------------------------------------------------------------- #
#  CLI entry point
# -------------------------------------------------------------------- #
if __name__ == "__main__":
    import sys

    config = sys.argv[1] if len(sys.argv) > 1 else "config/pipeline_config.yaml"
    pipeline = ETLPipeline(config_path=config)
    results = pipeline.run()

    print("\n--- Timing Summary ---")
    for phase, dur in results["timings"].items():
        print(f"  {phase:<12s}: {dur:.2f}s")
    print(f"\n--- Quality Scores ---")
    for name, report in results["quality_reports"].items():
        print(f"  {name}: {report['quality_score']}/100")
