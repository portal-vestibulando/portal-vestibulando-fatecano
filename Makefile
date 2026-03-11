# Variáveis
PYTHON = venv/bin/python
PIP = venv/bin/pip
PYTEST = venv/bin/pytest
RUFF = venv/bin/ruff
MANAGE = $(PYTHON) manage.py

.PHONY: help install setup-env migrate run test lint format load-data etl dump-data reset-db sast

help: ## Exibe esta ajuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Instala as dependências de desenvolvimento
	python3 -m venv venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements-dev.txt

setup-env: ## Cria o arquivo .env a partir do exemplo
	cp -n .env.example .env || true

migrate: ## Executa as migrações do banco de dados
	$(MANAGE) migrate

run: ## Inicia o servidor de desenvolvimento
	$(MANAGE) runserver

test: ## Executa os testes automatizados
	$(PYTEST) tests/ -v

lint: ## Executa a verificação de lint com ruff
	$(RUFF) check .

format: ## Formata o código com ruff
	$(RUFF) format .

etl: ## Executa os scripts de extração (HTML/PDF para CSV)
	$(PYTHON) scripts/demanda_html_para_csv_por_unidade.py
	$(PYTHON) scripts/classificados_pdf_para_csv.py

load-data: ## Popula o banco de dados com os CSVs normalizados
	$(MANAGE) load_data --ano-classificados=2026 --semestre-classificados=1

import-dump: ## Importa os dados do core_dump.json
	$(MANAGE) loaddata data/core_dump.json

dump-data: ## Exporta os dados atuais para o core_dump.json
	$(MANAGE) dumpdata core --indent 2 > data/core_dump.json

reset-db: ## Apaga o banco de dados e recria tudo do zero (migrações + load)
	rm -f db.sqlite3
	$(MAKE) migrate
	$(MAKE) load-data

createsuperuser: ## Cria um superusuário para o admin
	$(MANAGE) createsuperuser

sast: ## Executa análise de segurança estática (Bandit + Safety)
	@echo "==> Bandit: análise do código-fonte"
	venv/bin/bandit -c bandit.toml -r apps/ scripts/ config/
	@echo ""
	@echo "==> pip-audit: vulnerabilidades nas dependências"
	venv/bin/pip-audit -r requirements.txt
