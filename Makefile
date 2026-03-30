PYTHON ?= python
PIP ?= pip

setup:
	$(PIP) install -e ".[dev,dashboard]"

test:
	PYTHONPATH=src pytest tests/ -v --cov=agentdesk --cov=api --cov-report=term-missing

run:
	PYTHONPATH=src uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

dashboard:
	PYTHONPATH=src streamlit run src/dashboard/app.py

docker-up:
	docker compose up -d --build

demo:
	PYTHONPATH=src python scripts/run_demo.py

lint:
	ruff check src/ tests/ scripts/
