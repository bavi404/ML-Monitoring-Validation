from __future__ import annotations

import argparse
import random
import time
from pathlib import Path

import pandas as pd


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Create sample parquet data")
    p.add_argument("output", help="Output parquet path")
    p.add_argument("--rows", type=int, default=5000)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    rows = []
    now = int(time.time())
    for i in range(args.rows):
        rows.append(
            {
                "feature_name": "feature_value",
                "feature_value": float(random.gauss(50, 10)),
                "category": random.choice(["A", "B", "C"]),
                "timestamp": now - random.randint(0, 3600),
            }
        )
    df = pd.DataFrame(rows)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out)
    print(f"Wrote {len(df)} rows to {out}")


if __name__ == "__main__":
    main()


