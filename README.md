# Healthcare Analytics Platform

An integrated healthcare intelligence reference platform for patient risk, hospital
operations, disease burden, appointment access, resource forecasting, explainable machine
learning, governed APIs, and executive reporting.

> **Safety:** the included data are synthetic. Predictions are demonstration-grade decision
> support—not diagnoses—and require local clinical, privacy, security, fairness, and
> regulatory validation before any operational use.

## Business problem

Hospital leaders need a shared view of high-risk cohorts, readmissions, changing disease
burden, department pressure, bed requirements, treatment outcomes, missed appointments,
and future demand. This repository joins those questions into one reproducible stack rather
than a collection of disconnected notebooks.

## What is included

- Deterministic relational synthetic data for patients, admissions, appointments, and daily operations
- Contract validation, missingness and duplicate profiling, date parsing, and feature engineering
- PostgreSQL schema with 11 clinical/operational tables, indexes, views, and a stored function
- Patient, disease, treatment, appointment, and department-pressure analytics
- Cross-validated automatic classifier selection and persisted inference pipelines
- SARIMA versus seasonal-naive backtesting with MAE, RMSE, MAPE, and uncertainty intervals
- Model-agnostic global explainability and plain-language risk narratives
- 13-page enterprise Streamlit command centre
- Versioned FastAPI endpoints with Pydantic validation and OpenAPI documentation
- Automated PDF, Excel, and CSV executive report packs
- Pytest suite, Docker Compose, CI, typed configuration, logging, and deployment guidance

Optional XGBoost, LightGBM, CatBoost, Prophet, Optuna, and SHAP packages can be added for
local benchmarking. The default installation deliberately uses stable CPU-friendly models
so the complete platform runs on an ordinary laptop.

Install all extended benchmarking backends with
`pip install -r requirements-ml-extended.txt`; optional estimators are discovered at runtime.

## Architecture

```mermaid
flowchart LR
  S["Public or synthetic data"] --> Q["Quality contracts"]
  Q --> C["Canonical data layer"]
  C --> A["Domain analytics"]
  C --> M["Features & model selection"]
  C --> T["Forecast backtesting"]
  A --> UI["Streamlit"]
  M --> API["FastAPI"]
  T --> UI
  T --> API
  A --> R["PDF · Excel · CSV"]
  DB[("PostgreSQL")] <--> C
```

See [the architecture notes](docs/ARCHITECTURE.md), [data dictionary](docs/DATA_DICTIONARY.md),
and [model card](docs/MODEL_CARD.md).

## Repository layout

```text
healthcare-analytics-platform/
├── config/                  # runtime configuration
├── data/{raw,processed,external}
├── database/                # PostgreSQL schema and reference seeds
├── deployment/              # production deployment guidance
├── docs/                    # architecture, dictionary, model governance
├── models/                  # generated model artefacts and metadata
├── notebooks/               # EDA and model development using production modules
├── reports/generated/       # generated report bundles
├── src/
│   ├── api/                 # FastAPI and Pydantic contracts
│   ├── data/                # ingestion, generation, validation
│   ├── features/            # leakage-safe feature sets
│   ├── forecasting/         # validated demand forecasts
│   ├── models/              # training, inference, explainability
│   ├── patients|operations|appointments|treatments/
│   ├── pipelines/           # end-to-end pipeline
│   └── reports|visualization|utils/
├── streamlit_app/           # command centre and 13 pages
└── tests/                   # data, business logic, ML, forecasting, API, DB
```

## Technology stack

Python 3.11+, pandas, NumPy, scikit-learn, statsmodels, Plotly, Streamlit, FastAPI,
Pydantic, SQLAlchemy, PostgreSQL, ReportLab, openpyxl, Pytest, Docker, and GitHub Actions.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux
python -m src.pipelines.run_pipeline
```

Start the dashboard:

```bash
streamlit run streamlit_app/app.py
```

Start the API:

```bash
uvicorn src.api.main:app --reload
```

Open `http://localhost:8501` for the dashboard and `http://localhost:8000/docs` for
interactive API documentation.

## Containers

```bash
copy .env.example .env
docker compose up --build
```

This starts PostgreSQL, the API, and Streamlit. PostgreSQL initialises from the versioned
schema and seed scripts.

## API examples

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/predict/readmission \
  -H "Content-Type: application/json" \
  -d '{"age":68,"gender":"Female","insurance":"Public","chronic_conditions":3,
       "department":"Cardiology","diagnosis":"Heart disease","emergency":1,
       "length_of_stay":7}'

curl -X POST http://localhost:8000/forecast/admissions \
  -H "Content-Type: application/json" -d '{"horizon_days":30}'
```

Additional endpoints cover disease risk, length of stay, appointment non-attendance,
mortality, bed occupancy, and de-identified patient lookup.

## Machine-learning lifecycle

1. Validate keys and mandatory columns.
2. Join encounter context without exposing identifiers.
3. Split a stratified holdout.
4. Compare logistic regression, decision tree, random forest, and gradient boosting.
5. Select by cross-validated ROC AUC.
6. Report ROC AUC, precision, recall, F1, and accuracy on the holdout.
7. Persist the entire preprocessing-and-model pipeline plus JSON metadata.
8. Explain global model behaviour and translate risk into reviewed, non-diagnostic language.

Forecasting independently backtests seasonal naive and SARIMA candidates, selects by
validation MAE, and emits a future interval rather than a misleading point estimate alone.

## Testing

```bash
pytest --cov=src --cov-report=term-missing
python -m compileall -q src streamlit_app
```

Tests cover relational integrity, contracts, leakage-safe features, KPI bounds,
operational pressure, model training, forecast intervals, database connectivity, and API
contracts.

## Business value

- A common metric layer reduces conflicting executive and operational reports.
- Risk stratification supports focused care-management review.
- Demand intervals make capacity conversations explicit about uncertainty.
- Model metadata and human-readable narratives improve transparency.
- Reproducible report packs shorten recurring board and service-line reporting.

## Production roadmap

Before real-world use: connect governed EHR/FHIR feeds, adopt migration tooling and a model
registry, implement SSO/RBAC and audit events, validate local coding and outcomes, assess
subgroup calibration and clinical utility, add drift/quality observability, perform privacy
and threat reviews, and establish accountable clinical safety and rollback processes.

See [deployment guidance](deployment/DEPLOYMENT.md) for operational controls.
