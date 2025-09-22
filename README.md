# ML Feature Store Monitoring and Validation Tool

Monitor ML feature data quality and drift across batch and streaming pipelines. Provides metrics, alerts (Slack/email), and a lightweight Streamlit dashboard. Runs locally via Docker Compose and can be deployed to Kubernetes.

## Features
- Batch sampling via Spark from files or tables
- Streaming validation from Kafka topics
- Data quality expectations and drift detection
- Prometheus metrics export and Grafana dashboards
- Streamlit dashboard for quick insights
- Slack webhook or SMTP email alerts

## Quickstart (Local with Docker Compose)

1) Copy environment template and adjust values:
```bash
cp .env.example .env
```

2) Start stack (Kafka, app, Prometheus, Grafana):
```bash
docker compose up -d --build
```

3) Open services:
- Streamlit dashboard: http://localhost:8501
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (user: admin, pass: admin)

4) Produce sample streaming data:
```bash
docker compose exec app python -m app.scripts.seed_kafka
```

5) Run a streaming consumer with inline validator (best-effort demo):
```bash
docker compose exec app python - <<'PY'
from app.datasources.kafka_consumer import run_consumer
from app.validation.validator import Validator
import pandas as pd

v = Validator()
def handle(rec):
    # validate single-record DataFrame; extend as needed
    v.validate_batch(pd.DataFrame([rec]))

run_consumer(handle)
PY
```

6) Run a batch sample validation job:
```bash
docker compose exec app python -m app.scripts.run_batch_sampler --input data/sample_features.parquet
```

7) Run tests:
```bash
docker compose exec app pytest -q
```

## Local (no Docker)

Prereqs: Python 3.11+, Java 17 (for Spark), Kafka if streaming.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=$PWD
prometheus_multiproc_dir=$(mktemp -d)
export PROMETHEUS_MULTIPROC_DIR="$prometheus_multiproc_dir"
streamlit run app/dashboard.py
```

To run the streaming consumer locally (outside Docker):
```bash
python -c "from app.datasources.kafka_consumer import run_consumer; from app.validation.validator import Validator; import pandas as pd; v=Validator(); run_consumer(lambda r: v.validate_batch(pd.DataFrame([r])))"
```

## Configuration

See `config/base.yaml` for defaults. Override via env vars or mount a different config file.

Key env vars:
- `KAFKA_BOOTSTRAP_SERVERS` (e.g., kafka:9092)
- `KAFKA_TOPIC`
- `ALERT_SLACK_WEBHOOK`
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `ALERT_EMAIL_TO`

## Project Layout

```
app/
  __init__.py
  config.py
  utils/
  monitoring/
  datasources/
  validation/
  dashboard.py
config/
data/
tests/
```

## Kubernetes
See `k8s/` manifests. Create a `ConfigMap` from `config/base.yaml` or provide your own.

Apply manifests:
```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

Port-forward to access the dashboard and metrics:
```bash
kubectl port-forward svc/feature-monitor 8501:8501 9000:9000
```

Prometheus scrape can be enabled via annotations already present on the `Deployment`.

Upgrade image by setting `image` in `k8s/deployment.yaml` and re-applying.

## CI hints
- Run tests and lint in CI (GitHub Actions example):
```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -r requirements.txt
      - run: ruff check app tests
      - run: pytest -q
```

## License
MIT


