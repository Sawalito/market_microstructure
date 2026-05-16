.PHONY: install test test-fast demo train tournament lint format clean help

help:
	@echo "make install     - instala el paquete editable + dev deps"
	@echo "make test        - corre pytest"
	@echo "make test-fast   - skip tests marcados slow/training"
	@echo "make demo        - corre simulación corta (validación de integración)"
	@echo "make train       - entrena un agente RL"
	@echo "make tournament  - corre torneo entre agentes"
	@echo "make lint        - verifica formato y linting"
	@echo "make format      - aplica black + ruff fix"
	@echo "make clean       - limpia caches"

install:
	pip install -e ".[dev]"

test:
	pytest

test-fast:
	pytest -m "not slow and not training"

demo:
	python -m market_microstructure.engine.market

train:
	python -m market_microstructure.training.train_ppo

tournament:
	python -m market_microstructure.tournament.runner

lint:
	ruff check src/ tests/
	black --check src/ tests/

format:
	black src/ tests/
	ruff check --fix src/ tests/

clean:
	rm -rf .pytest_cache .ruff_cache .coverage htmlcov build dist *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf runs/ tb_logs/
