import os
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"


def _load_env_file(env_path: Path) -> None:
    """Populate environment variables from a .env file without overriding existing ones."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


_load_env_file(BASE_DIR / ".env")

from app.predictor import predict_price  # noqa: E402

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5500,http://127.0.0.1:5500",
    ).split(",")
    if origin.strip()
]

app = FastAPI(title="Used Car Price Prediction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class validation_input(BaseModel):
    name : Annotated[str, Field(min_length=1, description="Name of car")]
    company : Annotated[str, Field(min_length=1, description="Company of car")]
    year: Annotated[int, Field(gt=0, description="Year of Manufacture of car")]
    kms_driven: Annotated[int, Field(ge=0, description="Kilometers driven")]
    fuel_type: Annotated[str, Field(min_length=1, description="Fuel type of car")]
    
    @field_validator('name')
    def name_validator(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('Name must be a valid car name')
        return v

    @field_validator('company')
    def company_validator(cls, v):
        if v not in ['Maruti', 'Hyundai', 'Tata', 'Mahindra', 'Honda', 'Toyota', 'Ford', 'Volkswagen', 'Skoda', 'Renault', 'Nissan', 'BMW', 'Mercedes', 'Audi', 'Volvo', 'Jaguar', 'Land', 'Land Rover', 'Porsche', 'Lamborghini', 'Ferrari', 'McLaren', 'Maserati', 'Bentley', 'Rolls-Royce', 'Aston Martin', 'Lexus', 'Infiniti', 'Acura', 'Genesis', 'Kia', 'Subaru', 'Mitsubishi', 'Suzuki', 'Fiat', 'Jeep', 'Mini', 'Smart', 'Opel', 'Peugeot', 'Citroen', 'Dacia', 'Lada', 'Uaz', 'GAZ', 'ZAZ', 'Moskvich', 'Chevrolet', 'Datsun', 'Force', 'Hindustan']:
            raise ValueError('Company must be a valid company name')
        return v


    @field_validator('year')
    def year_validator(cls, v):
        if not 1950 <= v <= 2026:
            raise ValueError('Year must be between 1950 and 2026')
        return v
    
    @field_validator('kms_driven')
    def kms_driven_validator(cls, v):
        if not 0 <= v <= 1000000:
            raise ValueError('Kilometers driven must be between 0 and 1000000')
        return v 
    
    @field_validator('fuel_type')
    def fuel_type_validator(cls, v):
        if v not in ['Petrol', 'Diesel', 'CNG', 'LPG']:
            raise ValueError('Fuel type must be Petrol, Diesel, CNG, or LPG')
        return v
    
    

@app.get("/health")
def health():
    return {"status": "ok", "message": "Used Car Price Prediction API is running"}


@app.post("/predict")
async def predict(car: validation_input):
    try:
        prediction = predict_price(car.dict())
        return {
            "message": "Prediction API is working",
            "prediction": prediction,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to generate price prediction") from exc


if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    