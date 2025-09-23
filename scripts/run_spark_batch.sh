#!/bin/bash
# Run Spark batch job to process sample data

echo "Running Spark batch job on sample data..."

# Ensure sample data exists
if [ ! -f "examples/features_sample.csv" ]; then
    echo "Sample data not found, creating it..."
    python examples/producer.py --bootstrap-servers kafka:9092 --topic feature-events --rate 10 --duration 10
    # Convert to CSV format for batch processing
    python -c "
import pandas as pd
import numpy as np
import random

# Generate sample data
data = []
for i in range(1000):
    data.append({
        'feature_name': 'feature_value',
        'feature_value': random.gauss(50, 10),
        'category': random.choice(['A', 'B', 'C']),
        'timestamp': int(time.time()) - random.randint(0, 3600)
    })

df = pd.DataFrame(data)
df.to_csv('examples/features_sample.csv', index=False)
print('Created examples/features_sample.csv')
"
fi

# Run Spark job
python -m src.feature_monitor.spark_job \
    --input examples/features_sample.csv \
    --features feature_value \
    --limit 1000

echo "Spark batch job completed!"
