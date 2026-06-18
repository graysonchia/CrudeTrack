<div align="center">

# CrudeTrack

### Brent crude intelligence, from historical market data to 30-day forecasts

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=111827)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-async-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)

CrudeTrack combines live Brent futures data, reproducible machine-learning experiments, and an interactive dashboard in one full-stack forecasting application.

</div>

## What it does

- Downloads five years of Brent crude futures data from Yahoo Finance (`BZ=F`)
- Stores OHLCV history and forecast results in PostgreSQL
- Compares ARIMA, XGBoost, and stacked LSTM forecasting approaches
- Produces rolling 30-business-day forecasts with uncertainty bands
- Displays 90-day price history, model forecasts, predicted change, and RMSE
- Exposes a documented async FastAPI API for frontend and external clients

## Model results

<p align="center">
  <img src="docs/model-comparison.svg" alt="ARIMA, XGBoost, and LSTM evaluation metrics" width="900">
</p>

| Model | RMSE | MAE | MAPE |
|---|---:|---:|---:|
| ARIMA | 16.704 | 13.563 | 16.553% |
| XGBoost | 3.257 | 2.173 | 2.700% |
| **LSTM** | **3.241** | **2.155** | **2.605%** |

Metrics come from the notebook's held-out test sets. They describe this training run and are not a promise of future market performance.

## Architecture

```mermaid
flowchart LR
    YF[Yahoo Finance<br/>BZ=F] --> FETCH[Async data service]
    FETCH --> PG[(PostgreSQL)]
    PG --> API[FastAPI API]

    NB[Jupyter ML pipeline] --> ARIMA[ARIMA]
    NB --> XGB[XGBoost]
    NB --> LSTM[LSTM]

    ARIMA --> MODELS[(Model artifacts)]
    XGB --> MODELS
    LSTM --> MODELS
    MODELS --> API

    API --> UI[React dashboard]
    UI --> CHARTS[Price & forecast charts]
```

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite, Tailwind CSS, Recharts, Axios |
| API | FastAPI, Pydantic, Uvicorn |
| Data | PostgreSQL, SQLAlchemy 2.0 async, asyncpg, Alembic |
| ML | pandas, scikit-learn, statsmodels, XGBoost, TensorFlow/Keras |
| Source | yfinance, Brent futures ticker `BZ=F` |

## Repository layout

```text
CrudeTrack/
├── backend/
│   ├── alembic/              # Async PostgreSQL migrations
│   ├── app/
│   │   ├── models/           # SQLAlchemy price and forecast models
│   │   ├── routers/          # Price, forecast, and metrics endpoints
│   │   ├── schemas/          # Pydantic response schemas
│   │   └── services/         # Data ingestion and model inference
│   └── scripts/              # Price-fetching command
├── frontend/
│   └── src/
│       ├── components/       # Recharts and dashboard UI
│       ├── pages/            # Main dashboard
│       └── services/         # Axios API client
├── ml/
│   ├── notebooks/            # End-to-end training pipeline
│   └── models/               # Locally generated model artifacts
└── docs/                     # README visuals
```

## Local setup

### Prerequisites

- Python 3.11
- Node.js 20+
- PostgreSQL 15+

### 1. Clone and configure PostgreSQL

```powershell
git clone https://github.com/graysonchia/CrudeTrack.git
cd CrudeTrack
createdb crudetrack
```

Create the backend environment:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set your credentials in `backend/.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/crudetrack
SECRET_KEY=replace-with-a-long-random-string
```

URL-encode special characters in the password, such as `@` as `%40`.

Apply the schema and import market history:

```powershell
alembic upgrade head
python -m scripts.fetch_prices
```

### 2. Train the models

Register the project environment as a Jupyter kernel:

```powershell
python -m ipykernel install --user --name crudetrack --display-name "CrudeTrack (Python 3.11)"
cd ..
jupyter lab
```

Open `ml/notebooks/crudetrack_analysis.ipynb`, select **CrudeTrack (Python 3.11)**, and run all cells. This creates:

```text
ml/models/arima_model.pkl
ml/models/xgboost_model.pkl
ml/models/lstm_model.keras
ml/models/lstm_scaler.pkl
ml/models/metrics.json
```

Model binaries are intentionally excluded from Git because they are generated artifacts.

### 3. Run the API

From `backend/` with the virtual environment activated:

```powershell
uvicorn app.main:app --reload --port 8000
```

- API: `http://localhost:8000`
- Interactive docs: `http://localhost:8000/docs`

### 4. Run the dashboard

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/api/prices?days=365` | Most recent stored OHLCV prices |
| `GET` | `/api/forecast?model=arima` | 30-day ARIMA forecast |
| `GET` | `/api/forecast?model=xgboost` | 30-day XGBoost forecast |
| `GET` | `/api/forecast?model=lstm` | 30-day LSTM forecast |
| `GET` | `/api/forecast/metrics` | Saved evaluation metrics |

## Verification

```powershell
# Backend syntax
python -m compileall backend\app backend\alembic backend\scripts

# Frontend
cd frontend
npm run lint
npm run build
```

## Notes

- Native Windows TensorFlow runs on CPU for current releases. Use WSL2 for supported NVIDIA GPU training.
- ARIMA uses its fitted confidence interval. XGBoost and LSTM use a historical-volatility-based interval.
- This project is educational software, not financial advice.
