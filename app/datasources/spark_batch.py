from __future__ import annotations

from typing import Optional

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import col


def get_spark(app_name: str = "feature-batch-sampler") -> SparkSession:
    return (
        SparkSession.builder.appName(app_name)
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )


def read_df(spark: SparkSession, input_path: str) -> DataFrame:
    if input_path.endswith(".parquet"):
        return spark.read.parquet(input_path)
    if input_path.endswith(".json"):
        return spark.read.json(input_path)
    if input_path.endswith(".csv"):
        return spark.read.option("header", True).csv(input_path, inferSchema=True)
    # default to parquet
    return spark.read.parquet(input_path)


def sample_features(df: DataFrame, limit: Optional[int] = 10000) -> DataFrame:
    if limit is not None:
        return df.limit(limit)
    return df


