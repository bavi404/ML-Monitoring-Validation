#!/usr/bin/env python3
"""
Sample producer script to generate synthetic feature data and send to Kafka.
"""

import json
import random
import time
import math
from datetime import datetime
from confluent_kafka import Producer
import argparse


def create_producer(bootstrap_servers: str) -> Producer:
    """Create Kafka producer."""
    conf = {
        'bootstrap.servers': bootstrap_servers,
        'client.id': 'feature-producer'
    }
    return Producer(conf)


def generate_feature_record(timestamp: int) -> dict:
    """Generate a synthetic feature record."""
    # Simulate some drift over time
    base_value = 50 + 10 * math.sin(timestamp / 3600)  # Hourly cycle
    noise = random.gauss(0, 5)
    
    return {
        "feature_name": "feature_value",
        "feature_value": round(base_value + noise, 2),
        "category": random.choice(["A", "B", "C"]),
        "timestamp": timestamp
    }


def main():
    parser = argparse.ArgumentParser(description="Feature data producer")
    parser.add_argument("--bootstrap-servers", default="localhost:9092",
                       help="Kafka bootstrap servers")
    parser.add_argument("--topic", default="feature-events",
                       help="Kafka topic")
    parser.add_argument("--rate", type=float, default=1.0,
                       help="Records per second")
    parser.add_argument("--duration", type=int, default=300,
                       help="Duration in seconds (0 for infinite)")
    
    args = parser.parse_args()
    
    producer = create_producer(args.bootstrap_servers)
    
    print(f"Producing to {args.topic} at {args.rate} records/sec")
    print("Press Ctrl+C to stop")
    
    start_time = time.time()
    record_count = 0
    
    try:
        while True:
            current_time = int(time.time())
            record = generate_feature_record(current_time)
            
            producer.produce(
                args.topic,
                key=str(record_count),
                value=json.dumps(record),
                callback=lambda err, msg: print(f"Sent: {msg.key()}") if err is None else print(f"Failed: {err}")
            )
            
            record_count += 1
            
            # Check duration limit
            if args.duration > 0 and (time.time() - start_time) >= args.duration:
                break
                
            # Rate limiting
            time.sleep(1.0 / args.rate)
            
    except KeyboardInterrupt:
        print("\nStopping producer...")
    finally:
        producer.flush()
        print(f"Produced {record_count} records")


if __name__ == "__main__":
    main()
