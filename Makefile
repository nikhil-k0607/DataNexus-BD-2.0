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
