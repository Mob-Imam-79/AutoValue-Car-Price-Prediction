import os
from pathlib import Path
import pickle

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_MODEL_PATH = BASE_DIR / "model" / "LinearRegressionModel.pkl"


def _resolve_model_path() -> Path:
    configured = os.getenv("MODEL_PATH", "").strip()
    if not configured:
        return DEFAULT_MODEL_PATH
    path = Path(configured)
    return path if path.is_absolute() else BASE_DIR / path


def model_loader():
    """Load and return the pickled prediction model."""
    model_path = _resolve_model_path()
    try:
        with open(model_path, "rb") as file:
            return pickle.load(file)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Model file not found at {model_path}") from exc
    except (pickle.UnpicklingError, EOFError, OSError) as exc:
        raise RuntimeError(f"Failed to load model from {model_path}") from exc
