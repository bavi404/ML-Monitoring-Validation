from __future__ import annotations

"""
Simple Spark job: read parquet/csv, compute numeric stats for selected column(s),
and write metrics to the metrics-store API.
"""

import argparse
import time
from typing import List

import pandas as pd
from pyspark.sql import SparkSession

from .metrics import compute_numeric_stats
from .storage import post_metrics


def get_spark(app_name: str = "feature-spark-job") -> SparkSession:
    return (
        SparkSession.builder.appName(app_name)
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Feature Spark metrics job")
    p.add_argument("--input", required=True, help="Input path (parquet/csv)")
    p.add_argument("--features", nargs="+", required=True, help="Feature column names")
    p.add_argument("--limit", type=int, default=50000)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    spark = get_spark()
    if args.input.endswith(".parquet"):
        df = spark.read.parquet(args.input)
    elif args.input.endswith(".csv"):
        df = spark.read.option("header", True).csv(args.input, inferSchema=True)
    else:
        df = spark.read.parquet(args.input)
    if args.limit:
        df = df.limit(args.limit)
    pdf: pd.DataFrame = df.select(*args.features).toPandas()
    ts = time.time()
    batch = []
    for col in args.features:
        stats = compute_numeric_stats(pdf[col])
        stats["last_seen"] = ts
        batch.append({"feature": col, "timestamp": ts, "stats": stats, "drift": {}})
    if batch:
        post_metrics(batch)


if __name__ == "__main__":
    main()


