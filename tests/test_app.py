import json
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "backend"))

import app.main as main_mod  # noqa: E402
from app.predictor import predict_price  # noqa: E402


async def call_asgi(method: str, path: str, body: dict | None = None) -> tuple[int, dict | str]:
    """Invoke the FastAPI ASGI app directly without opening a network socket."""
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "headers": [(b"content-type", b"application/json")],
        "client": ("127.0.0.1", 12345),
        "server": ("127.0.0.1", 8000),
    }
    sent = []
    body_bytes = json.dumps(body).encode() if body is not None else b""
    request_sent = False

    async def receive():
        nonlocal request_sent
        if not request_sent:
            request_sent = True
            return {"type": "http.request", "body": body_bytes, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    await main_mod.app(scope, receive, send)
    status = sent[0]["status"]
    raw_body = b"".join(msg.get("body", b"") for msg in sent[1:]).decode("utf-8", errors="replace")
    try:
        return status, json.loads(raw_body)
    except json.JSONDecodeError:
        return status, raw_body


class CarPredictionAPITests(unittest.IsolatedAsyncioTestCase):
    async def test_health_endpoint(self):
        status, payload = await call_asgi("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")

    async def test_predict_valid_car(self):
        status, payload = await call_asgi(
            "POST",
            "/predict",
            {
                "name": "Audi A3 Cabriolet",
                "company": "Audi",
                "year": 2016,
                "kms_driven": 25000,
                "fuel_type": "Petrol",
            },
        )
        self.assertEqual(status, 200)
        self.assertIsInstance(payload["prediction"], float)
        self.assertGreater(payload["prediction"], 0)

    async def test_predict_truncates_full_name_consistently(self):
        _, full_res = await call_asgi(
            "POST",
            "/predict",
            {
                "name": "Mahindra Jeep CL550 MDI",
                "company": "Mahindra",
                "year": 2006,
                "kms_driven": 43,
                "fuel_type": "Diesel",
            },
        )
        _, short_res = await call_asgi(
            "POST",
            "/predict",
            {
                "name": "Mahindra Jeep CL550",
                "company": "Mahindra",
                "year": 2006,
                "kms_driven": 43,
                "fuel_type": "Diesel",
            },
        )
        self.assertAlmostEqual(full_res["prediction"], short_res["prediction"])

    async def test_predict_rejects_invalid_input(self):
        status, payload = await call_asgi(
            "POST",
            "/predict",
            {
                "name": "   ",
                "company": "Audi",
                "year": 2016,
                "kms_driven": -10,
                "fuel_type": "Petrol",
            },
        )
        self.assertEqual(status, 422)
        self.assertIn("detail", payload)

    def test_predictor_raises_value_error_on_missing_fields(self):
        with self.assertRaises(ValueError):
            predict_price({})

    async def test_predict_handles_unexpected_inference_error(self):
        original_predict = main_mod.predict_price
        main_mod.predict_price = lambda _: (_ for _ in ()).throw(RuntimeError("boom"))
        try:
            status, payload = await call_asgi(
                "POST",
                "/predict",
                {
                    "name": "Audi A3 Cabriolet",
                    "company": "Audi",
                    "year": 2016,
                    "kms_driven": 25000,
                    "fuel_type": "Petrol",
                },
            )
            self.assertEqual(status, 500)
            self.assertEqual(payload["detail"], "Failed to generate price prediction")
        finally:
            main_mod.predict_price = original_predict


if __name__ == "__main__":
    unittest.main()
