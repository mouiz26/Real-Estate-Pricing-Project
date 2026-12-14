import os
import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.joblib")
DATA_PATH = os.path.join(BASE_DIR, "algeria_house_prices.csv")

CATEGORICAL_FEATURES = ["wilaya_code", "property_type"]
NUMERIC_FEATURES = [
    "location_tier",
    "surface_m2",
    "rooms",
    "bathrooms",
    "floor",
    "building_age_years",
    "condition_score",
    "has_elevator",
    "has_parking",
    "has_garden_or_terrace",
    "has_legal_deed",
    "distance_to_center_km",
]
ALL_FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES


def train_and_save_model() -> TransformedTargetRegressor:
    """Train the scikit-learn MLPRegressor pipeline from CSV and save to disk."""
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at '{DATA_PATH}'. Place 'algeria_house_prices.csv' in the project folder."
        )

    df = pd.read_csv(DATA_PATH)
    X = df[ALL_FEATURES]
    y = df["price_dzd"]

    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
            ("num", StandardScaler(), NUMERIC_FEATURES),
        ]
    )

    mlp = MLPRegressor(
        hidden_layer_sizes=(128, 64),
        activation="relu",
        solver="adam",
        alpha=1e-3,
        max_iter=300,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42,
    )

    pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("regressor", mlp)])
    model = TransformedTargetRegressor(
        regressor=pipeline,
        func=np.log1p,
        inverse_func=np.expm1,
    )
    model.fit(X_train, y_train)
    joblib.dump(model, MODEL_PATH)
    return model


def get_model() -> TransformedTargetRegressor:
    """Load saved model or train it on first run."""
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return train_and_save_model()


def format_centimes(price_dzd: float) -> str:
    """Convert DZD to Algerian colloquial Centimes (Millions / Milliards)."""
    millions_centimes = price_dzd / 10_000.0
    if millions_centimes >= 1_000.0:
        return f"{millions_centimes / 1_000.0:.2f} Milliards de centimes"
    return f"{millions_centimes:,.0f} Millions de centimes"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        payload = request.get_json(force=True)
        row = {
            "wilaya_code": int(payload["wilaya_code"]),
            "property_type": int(payload["property_type"]),
            "location_tier": int(payload["location_tier"]),
            "surface_m2": float(payload["surface_m2"]),
            "rooms": int(payload["rooms"]),
            "bathrooms": int(payload["bathrooms"]),
            "floor": int(payload["floor"]),
            "building_age_years": int(payload["building_age_years"]),
            "condition_score": int(payload["condition_score"]),
            "has_elevator": int(bool(payload.get("has_elevator", 0))),
            "has_parking": int(bool(payload.get("has_parking", 0))),
            "has_garden_or_terrace": int(bool(payload.get("has_garden_or_terrace", 0))),
            "has_legal_deed": int(bool(payload.get("has_legal_deed", 0))),
            "distance_to_center_km": float(payload["distance_to_center_km"]),
        }

        if row["surface_m2"] <= 0:
            return jsonify({"error": "Surface area must be greater than 0 m²."}), 400

        input_df = pd.DataFrame([row], columns=ALL_FEATURES)
        model = get_model()
        raw_pred = float(model.predict(input_df)[0])
        predicted_dzd = max(round(raw_pred / 10_000.0) * 10_000, 1_000_000)
        price_per_m2 = round(predicted_dzd / row["surface_m2"])

        return jsonify({
            "predicted_price_dzd": predicted_dzd,
            "formatted_dzd": f"{predicted_dzd:,.0f} DZD",
            "formatted_centimes": format_centimes(predicted_dzd),
            "price_per_m2": f"{price_per_m2:,.0f} DZD/m²",
        })
    except KeyError as exc:
        return jsonify({"error": f"Missing required field: {exc}"}), 400
    except (ValueError, TypeError) as exc:
        return jsonify({"error": f"Invalid numeric input: {exc}"}), 400
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 500
    except Exception as exc:
        return jsonify({"error": f"Prediction failed: {exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
