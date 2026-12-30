<div align="center">

# 🚗 AutoValue — Used Car Price Prediction

### *Instant ML-Powered Used Car Market Valuations.*

A full-stack **FastAPI** and **Scikit-Learn** used car price prediction platform trained on real Quikr automotive listings, paired with a dark showroom web interface, smart brand/model auto-locking, and production-ready deployment support.

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.170.5-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.10.0-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![CI](https://github.com/Mob-Imam-79/AutoValue-Car-Price-Prediction/actions/workflows/python-ci.yml/badge.svg)](https://github.com/Mob-Imam-79/AutoValue-Car-Price-Prediction/actions/workflows/python-ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Mob--Imam--79%2FAutoValue-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Mob-Imam-79/AutoValue-Car-Price-Prediction)

[Overview](#-project-overview) • [Features](#-key-features) • [Architecture](#-project-architecture) • [Structure](#-project-structure) • [Setup](#-installation--setup) • [API Reference](#-api-reference) • [Deployment](#-deployment)

</div>

---

## 📖 Project Overview

**AutoValue** estimates used car resale values in Indian Rupees (INR) from five vehicle attributes (`name`, `company`, `year`, `kms_driven`, and `fuel_type`). It combines an end-to-end **Scikit-Learn** preprocessing + `LinearRegression` pipeline with a **FastAPI** backend and a responsive static frontend served seamlessly on the same origin.

| Component | Implementation Details |
| :--- | :--- |
| **ML Pipeline** | Pickled `Pipeline` (`ColumnTransformer` + `OneHotEncoder` + `LinearRegression`) trained on `815` cleaned Quikr listings (`254` models, `25` brands). |
| **Preprocessing Alignment** | Truncates incoming car names to their first `3` words to match training-time feature normalization, with `handle_unknown="ignore"` resilience. |
| **Smart Frontend UI** | Responsive dark-glass automotive dashboard (`HTML5` / `CSS3` / `Vanilla JS`) with `254`-model autocomplete and automatic company locking. |
| **API & Validation** | **FastAPI** + **Pydantic v2** field constraints (`year`: `1950–2026`, `kms_driven`: `0–1,000,000`), structured HTTP `400` / `422` / `500` responses, and `/docs`. |
| **Deployment & CI** | Environment-driven `.env` config, `Dockerfile`, `Procfile`, `render.yaml`, `unittest` suite, and GitHub Actions CI. |

---

## ✨ Key Features

- **Automatic Brand Matching & Locking:** Selecting or typing a car model (e.g., `Audi A3 Cabriolet`) automatically selects `Audi` and disables mismatched manufacturer options so users cannot submit conflicting brand/model pairs.
- **254 Supported Car Models & 25 Manufacturers:** Built-in searchable `<datalist>` covering every trained model in the dataset alongside `Petrol` and `Diesel` fuel selection.
- **Resilient Inference & Error Handling:** Graceful client-side `try / catch` handling for network or API failures, paired with server-side model loading and inference exception handlers.
- **Zero-Friction Full-Stack Hosting:** FastAPI serves the `frontend/` static assets at `/` and exposes `/predict`, `/health`, and `/docs` under one process.

---

## 🛠️ Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Backend Framework** | FastAPI `0.170.5`, Starlette, Uvicorn `0.58.0`, Pydantic `2.14.4` |
| **Machine Learning** | Scikit-Learn `1.10.0`, Pandas `3.1.2`, NumPy `2.6.0` |
| **Frontend** | HTML5, CSS3 (dark-glass theme), Vanilla JavaScript (`Fetch API`) |
| **Testing & DevOps** | Python `unittest`, GitHub Actions CI, Docker, Render (`render.yaml` & `Procfile`) |

---

## 🏗️ Project Architecture

```mermaid
flowchart LR
    Browser["Web Browser / API Client"] -->|"GET / (UI) & POST /predict (JSON)"| FastAPI["FastAPI App (backend/app/main.py)"]
    FastAPI -->|"Pydantic v2 Validation"| Schema["validation_input Schema"]
    Schema -->|"3-word Name Normalization + DataFrame"| Predictor["Predictor (backend/app/predictor.py)"]
    Predictor -->|"Inference"| Model["LinearRegressionModel.pkl"]
    Loader["Model Loader (backend/app/model_loader.py)"] -->|"MODEL_PATH (.env)"| Model
```

---

## 📂 Project Structure

```text
AutoValue-Car-Price-Prediction/
├── .github/
│   └── workflows/
│       └── python-ci.yml         # Automated backend tests & JS syntax check
├── backend/
│   └── app/
│       ├── main.py               # FastAPI app, .env loader, CORS, routes, static mount
│       ├── predictor.py          # Feature normalization, DataFrame prep & inference
│       └── model_loader.py       # Pickled pipeline loader via MODEL_PATH
├── frontend/
│   ├── index.html                # Responsive form with 254 models & 25 brands
│   ├── style.css                 # Midnight automotive UI & card styling
│   └── index.js                  # Brand auto-lock, Fetch API & error handling
├── model/
│   └── LinearRegressionModel.pkl # Trained Scikit-Learn regression pipeline
├── other/
│   ├── car-price-prediction.ipynb
│   ├── quikr_car.csv
│   ├── cleaned_car.csv
│   └── LinearRegressionModel.pkl
├── tests/
│   └── test_app.py               # ASGI endpoint & error-handling unit tests
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── LICENSE
├── Procfile
├── README.md
└── requirements.txt
```

---

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Mob-Imam-79/AutoValue-Car-Price-Prediction.git
cd AutoValue-Car-Price-Prediction
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Default `.env` configuration:

```env
APP_ENV=development
HOST=0.0.0.0
PORT=8000
MODEL_PATH=model/LinearRegressionModel.pkl
ALLOWED_ORIGINS=http://localhost:5500,http://127.0.0.1:5500,http://localhost:8000,http://127.0.0.1:8000
```

### 4. Start the server

```bash
.venv/bin/uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open in your browser:
- **Web App:** `http://127.0.0.1:8000/`
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

### 5. Run tests

```bash
.venv/bin/python -m unittest discover -s tests -v
node --check frontend/index.js
```

---

## 📡 API Reference

### `GET /health`

```json
{
  "status": "ok",
  "message": "Used Car Price Prediction API is running"
}
```

### `POST /predict`

**Request Body:**

```json
{
  "name": "Audi A3 Cabriolet",
  "company": "Audi",
  "year": 2016,
  "kms_driven": 25000,
  "fuel_type": "Petrol"
}
```

**Response (`200 OK`):**

```json
{
  "message": "Prediction API is working",
  "prediction": 1991215.876239173
}
```

---

## ☁️ Deployment

### Docker

```bash
docker build -t autovalue-car-price-prediction .
docker run -p 8000:8000 --env-file .env autovalue-car-price-prediction
```

### Render (`render.yaml` / `Procfile`)

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
