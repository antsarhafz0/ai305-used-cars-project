"""AI305 Task 4: Flask API for the used-car models.

Routes
  GET  /health                -> is the app up and are the models loaded?
  POST /predict/price         -> best regression model (SVR) predicts Price in SAR
  POST /predict/gear_type     -> best classification model (Random Forest) predicts Gear_Type
"""
import logging
import time

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("car-api")

PRICE_MODEL_PATH = "models/price_model.joblib"
GEAR_MODEL_PATH = "models/gear_type_model.joblib"

# The exact input columns each saved pipeline was trained on (Parts 2 and 3).
NUMBERS = ["Year", "Engine_Size", "Mileage"]
PRICE_INPUTS = ["Year", "Engine_Size", "Mileage", "Make", "Type", "Origin",
                "Color", "Options", "Fuel_Type", "Gear_Type", "Region"]
GEAR_INPUTS = ["Year", "Engine_Size", "Mileage", "Price_listed", "Make", "Type",
               "Origin", "Color", "Options", "Fuel_Type", "Region"]

app = Flask(__name__)

log.info("Loading models...")
price_model = joblib.load(PRICE_MODEL_PATH)
gear_model = joblib.load(GEAR_MODEL_PATH)
log.info("Models loaded: %s, %s", PRICE_MODEL_PATH, GEAR_MODEL_PATH)


def read_car(required):
    """Turn the JSON body into a one-row DataFrame, or return an error message."""
    car = request.get_json(silent=True)
    if not isinstance(car, dict):
        return None, "Send a JSON object with the car's details."
    missing = [c for c in required if c not in car]
    if missing:
        return None, f"Missing fields: {missing}"
    try:
        for column in NUMBERS:
            car[column] = float(car[column])
    except (TypeError, ValueError):
        return None, f"These fields must be numbers: {NUMBERS}"
    return pd.DataFrame([car]), None


@app.get("/health")
def health():
    return jsonify(status="ok", models=["price (SVR)", "gear_type (Random Forest)"])


@app.post("/predict/price")
def predict_price():
    start = time.time()
    car, error = read_car(PRICE_INPUTS)
    if error:
        log.warning("/predict/price bad request: %s", error)
        return jsonify(error=error), 400

    price = float(price_model.predict(car[PRICE_INPUTS])[0])
    log.info("/predict/price input=%s -> %.0f SAR (%.0f ms)",
             car.iloc[0].to_dict(), price, (time.time() - start) * 1000)
    return jsonify(model="SVR", predicted_price_sar=round(price, -2))


@app.post("/predict/gear_type")
def predict_gear_type():
    start = time.time()
    required = [c for c in GEAR_INPUTS if c != "Price_listed"]
    car, error = read_car(required)
    if error:
        log.warning("/predict/gear_type bad request: %s", error)
        return jsonify(error=error), 400

    # Same rule as Part 3: a price of 0 (or no price) means "not listed".
    if "Price" in car:
        car["Price_listed"] = pd.to_numeric(car["Price"], errors="coerce").replace(0, np.nan)
    else:
        car["Price_listed"] = np.nan

    X = car[GEAR_INPUTS]
    label = gear_model.predict(X)[0]
    probs = dict(zip(gear_model.classes_, gear_model.predict_proba(X)[0].round(3).tolist()))
    log.info("/predict/gear_type input=%s -> %s %s (%.0f ms)",
             car.iloc[0].to_dict(), label, probs, (time.time() - start) * 1000)
    return jsonify(model="Random Forest", predicted_gear_type=label, probabilities=probs)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
