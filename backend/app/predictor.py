import pandas as pd
from app.model_loader import model_loader

FEATURE_COLUMNS = ["name", "company", "year", "kms_driven", "fuel_type"]

lr_model = model_loader()

# Prevent 500 ValueError when validated request values are unseen in the pickled encoder.
column_transformer = getattr(lr_model, "named_steps", {}).get("columntransformer")
if column_transformer is not None:
    for _, transformer, _ in getattr(column_transformer, "transformers_", []):
        if hasattr(transformer, "handle_unknown"):
            transformer.handle_unknown = "ignore"


def predict_price(car_input) -> float:
    """Predict used car price as a JSON-serializable float from a single input record."""
    try:
        data = car_input.model_dump() if hasattr(car_input, "model_dump") else dict(car_input)
        # The pickled model was trained on car names truncated to their first 3 words.
        data["name"] = " ".join(str(data["name"]).split()[:3])
        input_df = pd.DataFrame([data], columns=FEATURE_COLUMNS)
        prediction = lr_model.predict(input_df)
        return float(prediction[0])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid prediction input: {exc}") from exc
    except Exception as exc:
        raise RuntimeError(f"Prediction failed: {exc}") from exc