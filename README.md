# DataNexus BD 2.0

### Unified Big Data Engineering & AI Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)
![Apache Spark](https://img.shields.io/badge/Apache%20Spark-4.0-E25A1C?logo=apachespark)
![Kafka](https://img.shields.io/badge/Apache%20Kafka-Streaming-231F20?logo=apachekafka)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-Lakehouse-00ADD8)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-Orchestration-017CEE?logo=apacheairflow)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker)
![MLflow](https://img.shields.io/badge/MLflow-Experiment%20Tracking-0194E2?logo=mlflow)
![CI](https://github.com/nikhil-k0607/DataNexus-BD-2.0/actions/workflows/ci.yml/badge.svg)

## Overview

DataNexus BD 2.0 is an end-to-end data engineering,
analytics and machine learning platform designed to
transform heterogeneous datasets into actionable
business intelligence.

The platform integrates batch processing, event
streaming, medallion lakehouse architecture,
distributed storage, machine learning, workflow
orchestration, REST APIs and interactive dashboards.

It represents an expanded implementation of a
Post Graduate Certificate Programme in Big Data
Analytics capstone project at C-DAC.

## Business Domains

- Semiconductor market intelligence
- Renewable energy intelligence
- Environmental, Social and Governance (ESG) analytics
- Financial return forecasting
- Renewable electricity generation forecasting
- Financial anomaly detection

## System Architecture

```mermaid
flowchart TD

    A[Yahoo Finance] --> D[Python Batch Ingestion]
    B[Our World in Data] --> D
    C[Archived ESG Dataset] --> D

    D --> E[Raw CSV Storage]

    E --> F[Bronze Delta Lake]
    F --> G[Silver Delta Lake]
    G --> H[Gold Delta Lake]

    E --> K[Kafka Producer]
    K --> L[Apache Kafka]
    L --> M[Spark Structured Streaming]
    M --> N[Streaming Bronze]
    N --> O[Streaming Silver and Deduplication]

    H --> P[Feature Engineering]
    P --> Q[Spark MLlib]
    P --> R[Isolation Forest]

    Q --> S[MLflow]
    R --> S

    Q --> T[ML Gold Tables]
    R --> T

    H --> U[Analytics JSON Export]
    T --> U

    H --> V[HDFS and Hive Warehouse]

    U --> W[FastAPI]
    W --> X[Nginx]
    X --> Y[React Dashboard]

    Z[Apache Airflow] -. Orchestrates .-> D
    Z -. Orchestrates .-> F
    Z -. Orchestrates .-> G
    Z -. Orchestrates .-> H
    Z -. Orchestrates .-> P
    Z -. Orchestrates .-> U
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python, JavaScript, SQL, Bash |
| Data ingestion | Pandas, yfinance, Apache Kafka |
| Distributed processing | Apache Spark, PySpark |
| Streaming | Spark Structured Streaming |
| Lakehouse | Delta Lake |
| Distributed storage | Hadoop HDFS |
| Data warehouse | Apache Hive |
| Orchestration | Apache Airflow |
| Machine learning | Spark MLlib, Scikit-learn |
| Experiment tracking | MLflow |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, Recharts |
| Deployment | Docker, Docker Compose, Nginx |
| Testing | Pytest, Vitest, Playwright |
| CI | GitHub Actions |
| Version control | Git, GitHub |
| Development | Ubuntu, VS Code, uv |

## Medallion Architecture

### Bronze Layer

- Raw data ingestion
- Source metadata preservation
- Batch identification
- Ingestion timestamps
- Delta Lake storage

### Silver Layer

- Schema standardization
- Data type conversion
- Business rule validation
- Duplicate detection
- Invalid record quarantine
- Data quality enforcement

### Gold Layer

- Financial return calculations
- Moving averages and RSI
- Financial risk metrics
- Renewable energy aggregations
- Annual generation growth
- ESG risk classifications
- Machine learning predictions
- Anomaly detection summaries

## Dataset Overview

Recorded results from an initial local pipeline execution:

| Dataset | Records |
|---|---:|
| Semiconductor stocks | 19,264 |
| Renewable energy | 5,903 |
| Archived ESG | 245 |
| Total | 25,412 |

The financial dataset covers:

- NVIDIA (NVDA)
- Advanced Micro Devices (AMD)
- Intel (INTC)
- Broadcom (AVGO)
- Qualcomm (QCOM)
- Taiwan Semiconductor (TSM)
- ASML Holding (ASML)

Record counts may change after subsequent ingestion.

## Machine Learning

### Stock Return Forecasting

Models:

- Linear Regression
- Random Forest Regressor
- Gradient-Boosted Trees
- Zero-return baseline

Features include:

- Lagged returns
- Rolling average returns
- Rolling volatility
- Moving average ratios
- Relative Strength Index
- Volume change
- Momentum indicators

Evaluation metrics:

- MAE
- RMSE
- R-squared
- Directional accuracy

Models are evaluated using chronological data splits.

### Renewable Energy Forecasting

Models:

- Linear Regression
- Random Forest Regressor
- Persistence baseline

Selected validation results from a recorded run:

| Model | MAE (GWh) | RMSE (GWh) | R-squared |
|---|---:|---:|---:|
| Linear Regression | 2189.25 | 10890.76 | 0.9884 |
| Random Forest | 6058.88 | 31470.21 | 0.9032 |

These results are historical validation metrics and
do not represent future prediction accuracy.

### Financial Anomaly Detection

Algorithm: Isolation Forest

- Individual models for seven companies
- Thirteen financial features
- Chronological training and test split
- MLflow experiment tracking

Recorded evaluation results:

| Company | Test observations | Anomalies | Rate |
|---|---:|---:|---:|
| INTC | 541 | 174 | 32.16% |
| AVGO | 541 | 71 | 13.12% |
| QCOM | 541 | 48 | 8.87% |
| AMD | 541 | 41 | 7.58% |
| ASML | 541 | 31 | 5.73% |
| TSM | 541 | 28 | 5.18% |
| NVDA | 541 | 22 | 4.07% |
| Total | 3787 | 415 | 10.96% |

Anomalies represent statistically unusual observations,
not confirmed fraud or market manipulation.

## Interactive Dashboard

The application contains seven analytics modules:

1. Market Intelligence Overview
2. Stock Intelligence
3. Renewable Energy Intelligence
4. ESG Intelligence
5. ML Forecasting
6. Financial Anomaly Detection
7. Pipeline Monitor

Features:

- Responsive dark interface
- Interactive data visualizations
- Company and country filters
- Historical financial indicators
- Risk rankings
- Prediction comparisons
- Dataset availability monitoring
- Lazy-loaded React routes

## REST API

| Endpoint | Description |
|---|---|
| /api/health | Dataset availability |
| /api/overview | Platform summary |
| /api/data/stocks | Historical stock records |
| /api/data/indicators | Technical indicators |
| /api/data/risk | Financial risk metrics |
| /api/data/energy | Energy country analytics |
| /api/data/energy_growth | Annual energy growth |
| /api/data/esg | ESG risk records |
| /api/data/stock_predictions | Financial predictions |
| /api/data/energy_predictions | Energy predictions |
| /api/data/anomalies | Anomaly observations |
| /api/models/metrics | Model evaluation |
| /api/pipeline/status | Serving snapshot metadata |

Interactive API documentation is available through
FastAPI Swagger UI.

## Local Development

Prerequisites:

- Python 3.12
- Java 17
- Node.js 24
- Docker and Docker Compose
- Git

Clone the repository:

```bash
git clone https://github.com/nikhil-k0607/DataNexus-BD-2.0.git
cd DataNexus-BD-2.0
```

Create the Python environment:

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

Generate the batch datasets:

```bash
python pipeline.py --stage all
```

Generate machine learning outputs:

```bash
python -m src.ml.features.stock_features
python -m src.ml.training.stock_model
python -m src.ml.training.energy_model
python -m src.ml.training.anomaly_model
```

Export analytics snapshots:

```bash
python -m src.warehouse.api_export
```

Start FastAPI:

```bash
uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Start React in a separate terminal:

```bash
cd frontend
npm ci
npm run dev
```

Additional infrastructure configuration is required
for Kafka, HDFS, Hive and Airflow workflows.

## Docker Deployment

Generate analytics snapshots before starting the
application containers.

```bash
docker compose build
docker compose up -d
docker compose ps
```

Application URLs:

| Service | URL |
|---|---|
| React Dashboard | http://localhost:3000 |
| FastAPI Swagger | http://localhost:8001/docs |
| Backend Health | http://localhost:8001/api/health |

Stop containers:

```bash
docker compose down
```

Recorded local container resource usage:

| Container | Image size | Memory usage |
|---|---:|---:|
| Backend | 235 MB | 62.05 MiB |
| Frontend | 103 MB | 10.32 MiB |

These measurements were taken during a local
execution and are not production benchmarks.

## Automated Testing

The repository includes:

- FastAPI integration tests
- Bronze layer validation
- Silver layer validation
- Gold calculation tests
- Machine learning output validation
- React component tests
- API service tests
- Playwright browser tests

Run backend integration tests:

```bash
python -m pytest tests/integration/
```

Run data quality and ML tests after generating data:

```bash
python -m pytest tests/data_quality/
python -m pytest tests/ml/
```

Run frontend tests:

```bash
cd frontend
npm test
```

Run browser tests with the backend and datasets available:

```bash
npm run test:e2e
```

## Continuous Integration

GitHub Actions is configured to perform:

- Python integration tests
- Frontend component tests
- Dependency security audits
- React production builds
- Docker image builds

The workflow status badge reports the latest CI result.

## Engineering Highlights

- Batch and streaming ingestion
- Medallion lakehouse architecture
- Business-key deduplication
- Data quality validation
- Spark window functions
- Distributed data processing
- Chronological ML evaluation
- Baseline model comparisons
- Experiment tracking
- REST API development
- Frontend route-level code splitting
- Multi-stage Docker builds
- Automated testing
- Continuous integration

## Current Limitations

- Financial predictions are historical test results,
  not live forecasts.
- ESG ratings originate from an archived dataset.
- Kafka streaming is currently a separate processing
  branch from the primary batch Gold pipeline.
- The serving layer uses generated JSON snapshots.
- Airflow scheduling and full infrastructure portability
  require additional verification.
- Authentication and public deployment security remain
  future work.

## Roadmap

- [x] Local medallion lakehouse implementation
- [x] Kafka streaming implementation
- [x] Machine learning models
- [x] FastAPI backend
- [x] React analytics dashboard
- [x] Docker application packaging
- [x] GitHub repository integration
- [x] Automated test implementation
- [x] CI workflow configuration
- [ ] Comprehensive end-to-end validation
- [ ] Databricks migration
- [ ] Cloud object storage integration
- [ ] AWS deployment
- [ ] Azure integration
- [ ] Production monitoring
- [ ] Public application deployment

## Data Sources

- Yahoo Finance historical financial data
- Our World in Data energy dataset
- Archived ESG dataset

Users must comply with the original data providers'
terms, attribution requirements and redistribution
restrictions.

## Author

**Nikhil Khade**

- BE in Artificial Intelligence and Data Science
- PGCP in Big Data Analytics — C-DAC
- Interests: Data Engineering, AI, Machine Learning,
  Python Development and Cloud Computing

GitHub: https://github.com/nikhil-k0607

## Disclaimer

This project is intended for educational,
engineering and analytical purposes. It does not
provide investment advice or live trading signals.

