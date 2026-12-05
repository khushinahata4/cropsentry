"""Private inference service for the committed CropSentry models."""

import base64
import binascii
import hmac
import json
import math
import os
from datetime import date, datetime, timedelta
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from zoneinfo import ZoneInfo

from flask import Flask, jsonify, request
from PIL import Image, ImageOps, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1_200_000
ROOT = Path(__file__).resolve().parent.parent
DISEASE_DIR = ROOT / "disease_model" / "saved_model"
SOIL_FIELDS = {
    "surface": "soil_moisture_0_to_7cm (m³/m³)",
    "shallow": "soil_moisture_7_to_28cm (m³/m³)",
    "middle": "soil_moisture_28_to_100cm (m³/m³)",
    "deep": "soil_moisture_100_to_255cm (m³/m³)",
    "meanTemp": "T2M",
    "maxTemp": "T2M_MAX",
    "minTemp": "T2M_MIN",
    "humidity": "RH2M",
    "wind": "WS2M",
    "rain": "PRECTOTCORR",
}


def unavailable(reason):
    return jsonify(status="unavailable", reason=reason)


@lru_cache(maxsize=1)
def disease_model():
    import tensorflow as tf

    model = tf.keras.models.load_model(DISEASE_DIR / "cropsentry_mobilenetv2.keras", compile=False)
    labels = json.loads((DISEASE_DIR / "class_names.json").read_text())
    return tf, model, labels


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.before_request
def authorize():
    if request.path == "/health":
        return None
    secret = os.environ.get("ADVISORY_INFERENCE_KEY")
    if not secret or not hmac.compare_digest(
        request.headers.get("Authorization", "").encode(), f"Bearer {secret}".encode()
    ):
        return jsonify(error="unauthorized"), 401
    return None


@app.post("/soil")
def soil():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return unavailable("invalid_observations")
    if data.get("state") != "Karnataka" or data.get("district", "").strip().casefold() not in {
        "bengaluru", "bengaluru urban", "bangalore", "bangalore urban",
    }:
        return unavailable("outside_soil_coverage")
    if data.get("source") != "era5-land-nasa-power":
        return unavailable("incompatible_soil_source")
    rows = data.get("observations")
    if not isinstance(rows, list) or len(rows) != 2 or any(not isinstance(row, dict) for row in rows):
        return unavailable("two_daily_observations_required")
    try:
        prepared = []
        for row in rows:
            observed = date.fromisoformat(row["date"])
            values = [row[field] for field in SOIL_FIELDS]
            if not all(type(value) in {int, float} and math.isfinite(value) for value in values):
                return unavailable("invalid_observations")
            if (
                any(not 0 <= value <= 1 for value in values[:4])
                or not -60 <= row["minTemp"] <= row["meanTemp"] <= row["maxTemp"] <= 65
                or not 0 <= row["humidity"] <= 100
                or not 0 <= row["wind"] <= 100
                or not 0 <= row["rain"] <= 2000
            ):
                return unavailable("invalid_observations")
            prepared.append({"date": observed, **dict(zip(SOIL_FIELDS.values(), values))})
        prepared.sort(key=lambda row: row["date"])
        latest = prepared[-1]["date"]
        if latest - prepared[0]["date"] != timedelta(days=1):
            return unavailable("nonconsecutive_observations")
        if (datetime.now(ZoneInfo("Asia/Kolkata")).date() - latest).days != 1:
            return unavailable("stale_observations")
    except (ValueError, KeyError, TypeError, OverflowError):
        return unavailable("invalid_observations")

    try:
        import pandas as pd
        from environmental_model.predictor import predict_environmental_conditions

        result = predict_environmental_conditions(pd.DataFrame(prepared))
        value = result["predicted_surface_moisture"]
        if not math.isfinite(value) or not 0 <= value <= 1:
            return unavailable("invalid_prediction")
    except Exception:
        app.logger.exception("Soil model inference failed")
        return unavailable("inference_unavailable")
    return jsonify(
        status="ok", kind="soil", model="Random Forest", source="ERA5-Land / NASA POWER",
        observationDate=result["input_date"], predictionDate=result["prediction_date"],
        moisture=value, unit="m³/m³", depth="0–7 cm", coverage="Bengaluru-area gridded estimate",
    )


def read_leaf_photo(data):
    if not isinstance(data, dict) or not isinstance(data.get("image"), str):
        raise ValueError("Missing leaf photo")
    raw = base64.b64decode(data["image"], validate=True)
    if len(raw) > 800_000:
        raise ValueError("Photo exceeds size limit")
    with Image.open(BytesIO(raw), formats=["JPEG", "PNG"]) as photo:
        if photo.width * photo.height > 4_000_000 or min(photo.size) < 96:
            raise ValueError("Photo dimensions are outside the supported range")
        return ImageOps.exif_transpose(photo).convert("RGB")


invalid_photo = (UnidentifiedImageError, OSError, ValueError, binascii.Error, Image.DecompressionBombError)


@app.post("/leaf-quality")
def leaf_quality():
    try:
        pixels = read_leaf_photo(request.get_json(silent=True))
    except invalid_photo:
        return jsonify(quality="invalid"), 422
    sample = pixels.convert("L")
    sample.thumbnail((128, 128))
    levels = sample.histogram()
    total = sum(levels)
    if sum(levels[:32]) >= total * .85:
        quality = "dark"
    elif sum(levels[240:]) >= total * .85:
        quality = "bright"
    elif max(sum(levels[index:index + 16]) for index in range(241)) >= total * .96:
        quality = "low_detail"
    else:
        quality = "no_obvious_issue"
    return jsonify(quality=quality)


@app.post("/leaf")
def leaf():
    try:
        pixels = read_leaf_photo(request.get_json(silent=True)).resize((224, 224), Image.Resampling.NEAREST)
    except invalid_photo:
        return unavailable("invalid_image")

    try:
        import numpy as np

        tf, model, labels = disease_model()
        inputs = tf.keras.applications.mobilenet_v2.preprocess_input(
            np.asarray(pixels, dtype=np.float32)[None, ...]
        )
        scores = np.asarray(model(inputs, training=False))[0]
        if not np.isfinite(scores).all() or len(scores) != len(labels):
            return unavailable("invalid_prediction")
        best = sorted(range(len(scores)), key=lambda index: scores[index], reverse=True)[:3]
        return jsonify(
            status="ok", kind="leaf", model="MobileNetV2",
            candidates=[{"label": labels[str(index)], "score": float(scores[index])} for index in best],
            uncertain=bool(scores[best[0]] < .85 or scores[best[0]] - scores[best[1]] < .2),
        )
    except Exception:
        app.logger.exception("Leaf model inference failed")
        return unavailable("inference_unavailable")
