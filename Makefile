.RECIPEPREFIX := >

.PHONY: help batch bronze silver gold analytics check

help:
> @echo "DataNexus BD Commands"
> @echo "make batch     - Run Medallion pipeline"
> @echo "make bronze    - Run Bronze pipeline"
> @echo "make silver    - Run Silver pipeline"
> @echo "make gold      - Run Gold pipeline"
> @echo "make analytics - Query Gold tables"
> @echo "make check     - Check dependencies"

batch:
> .venv/bin/python pipeline.py --stage batch

bronze:
> .venv/bin/python pipeline.py --stage bronze

silver:
> .venv/bin/python pipeline.py --stage silver

gold:
> .venv/bin/python pipeline.py --stage gold

analytics:
> .venv/bin/python -m scripts.query_lakehouse

check:
> uv pip check

.PHONY: test-api test-data test-ml test-all

test-api:
	python -m pytest tests/integration/ -v

test-data:
	python -m pytest tests/data_quality/ -v

test-ml:
	python -m pytest tests/ml/ -v

test-all:
	python -m pytest tests/ -v

.PHONY: test-frontend test-e2e test-frontend-coverage

test-frontend:
	cd frontend && npm test

test-e2e:
	cd frontend && npm run test:e2e

test-frontend-coverage:
	cd frontend && npm run test:coverage

.PHONY: docker-build docker-up docker-down docker-logs docker-status docker-restart

docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

docker-status:
	docker compose ps

docker-restart:
	docker compose restart
