from __future__ import annotations

import argparse
from typing import Optional

import pandas as pd

from app.datasources.spark_batch import get_spark, read_df, sample_features
from app.utils.logging import get_logger
from app.validation.validator import Validator


logger = get_logger(__name__)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run batch sampler validation")
    p.add_argument("--input", required=True, help="Input dataset path (parquet/csv/json)")
    p.add_argument("--reference", required=False, help="Reference dataset path")
    p.add_argument("--limit", type=int, default=10000, help="Sample limit")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    spark = get_spark()
    logger.info("Reading input %s", args.input)
    df = read_df(spark, args.input)
    df = sample_features(df, limit=args.limit)
    pdf = df.toPandas()

    ref_pdf: Optional[pd.DataFrame] = None
    if args.reference:
        logger.info("Reading reference %s", args.reference)
        ref_df = read_df(spark, args.reference)
        ref_df = sample_features(ref_df, limit=args.limit)
        ref_pdf = ref_df.toPandas()

    validator = Validator()
    validator.validate_batch(pdf, reference_df=ref_pdf)
    logger.info("Batch validation completed")


if __name__ == "__main__":
    main()


