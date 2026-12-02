.PHONY: setup install dev test lint smoke data reproduce clean

setup:
	python -m venv .venv
	.\.venv\Scripts\python.exe -m pip install --upgrade pip
	.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check .

smoke:
	python scripts/download_data.py --dataset synthetic
	python scripts/run_stage.py --stage l0 --smoke
	python scripts/run_stage.py --stage l1 --smoke

data:
	python scripts/download_data.py --dataset synthetic
	python scripts/download_data.py --dataset datlinger2021 --prepare

reproduce:
	python scripts/reproduce.py $(RUN)

clean:
	rm -rf out_* .pytest_cache .ruff_cache build dist *.egg-info
	rm -rf data/processed/*
