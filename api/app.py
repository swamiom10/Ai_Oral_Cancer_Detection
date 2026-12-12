"""Prediction API: receives an image, asks the Roboflow workflow, returns {label, confidence}.

Configuration comes from environment variables (never hard-code the key):
    ROBOFLOW_API_KEY      required
    ROBOFLOW_WORKSPACE    default: vaibhavi-s-workspace
    ROBOFLOW_WORKFLOW_ID  default: ai-cancer-oral-1-v1-logic
    ALLOWED_ORIGINS       comma separated list, default: *
    MAX_UPLOAD_MB         default: 5
"""
import base64
import os

import requests
from flask import Flask, jsonify, request
from flask_cors import CORS

ROBOFLOW_URL = "https://serverless.roboflow.com/{workspace}/workflows/{workflow}"
ROBOFLOW_TIMEOUT_SECONDS = 30

# Leading bytes of the image formats we accept (checked in addition to the
# client-supplied content type, which can be faked).
IMAGE_SIGNATURES = (b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")


def is_supported_image(data: bytes) -> bool:
    if data.startswith(IMAGE_SIGNATURES):
        return True
    return data[:4] == b"RIFF" and data[8:12] == b"WEBP"


def extract_prediction(payload):
    """Turn a Roboflow workflow response into (label, confidence_percent).

    A classification result looks like
    {"outputs": [{"predictions": {"top": "CANCER", "confidence": 0.93,
                                  "predictions": [{"class": ..., "confidence": ...}]}}]}
    An unusable image gives top == "" and no predictions.
    """
    try:
        first_output = payload["outputs"][0]
    except (KeyError, IndexError, TypeError):
        raise ValueError("unexpected workflow response") from None

    result = next(
        (v for v in first_output.values()
         if isinstance(v, dict) and ("top" in v or "predictions" in v)),
        None,
    )
    if result is None:
        raise ValueError("no classification in workflow response")

    label = result.get("top") or ""
    confidence = result.get("confidence")

    candidates = result.get("predictions") or []
    if not label and candidates:
        best = max(candidates, key=lambda p: p.get("confidence", 0))
        label = best.get("class", "")
        confidence = best.get("confidence")

    if not label:
        return "Unknown", 0.0
    return label, round(float(confidence or 0) * 100, 2)


def create_app():
    app = Flask(__name__)
    max_mb = float(os.environ.get("MAX_UPLOAD_MB", "5"))
    app.config["MAX_CONTENT_LENGTH"] = int(max_mb * 1024 * 1024)

    origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "*").split(",") if o.strip()]
    CORS(app, origins=origins)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/predict")
    def predict():
        api_key = os.environ.get("ROBOFLOW_API_KEY")
        if not api_key:
            app.logger.error("ROBOFLOW_API_KEY is not set")
            return jsonify(error="Prediction service is not configured."), 500

        upload = request.files.get("file")
        if upload is None:
            return jsonify(error="No image uploaded. Send it as form field 'file'."), 400

        data = upload.read()
        if not data:
            return jsonify(error="Uploaded file is empty."), 400
        if not is_supported_image(data):
            return jsonify(error="Unsupported file. Upload a JPEG, PNG or WebP image."), 415

        url = ROBOFLOW_URL.format(
            workspace=os.environ.get("ROBOFLOW_WORKSPACE", "vaibhavi-s-workspace"),
            workflow=os.environ.get("ROBOFLOW_WORKFLOW_ID", "ai-cancer-oral-1-v1-logic"),
        )
        body = {"inputs": {"image": {"type": "base64", "value": base64.b64encode(data).decode()}}}

        try:
            resp = requests.post(
                url,
                headers={"Authorization": f"Bearer {api_key}"},
                json=body,
                timeout=ROBOFLOW_TIMEOUT_SECONDS,
            )
        except requests.Timeout:
            return jsonify(error="The AI model took too long to respond. Try again."), 504
        except requests.RequestException:
            app.logger.exception("Roboflow request failed")
            return jsonify(error="Could not reach the AI model."), 502

        if resp.status_code != 200:
            # Log the status only; never echo upstream details (could include account info).
            app.logger.error("Roboflow returned HTTP %s", resp.status_code)
            return jsonify(error="The AI model returned an error."), 502

        try:
            label, confidence = extract_prediction(resp.json())
        except ValueError:
            app.logger.exception("Unexpected Roboflow response")
            return jsonify(error="The AI model returned an unexpected response."), 502

        return jsonify(label=label, confidence=confidence)

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error=f"Image too large. Maximum size is {max_mb:g} MB."), 413

    return app


app = create_app()
