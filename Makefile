.PHONY: setup lint test format run dash up down logs

setup:
	pip install -r requirements.txt

lint:
	ruff check app tests

format:
	black app tests

test:
	pytest -q --cov=app --cov-report=term-missing

run:
	python -m app.monitoring.metrics_server & streamlit run app/dashboard.py

dash:
	streamlit run app/dashboard.py

up:
	docker compose up -d --build

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=200

