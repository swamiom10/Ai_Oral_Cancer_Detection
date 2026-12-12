import io

import pytest
import requests

import app as api

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
KEY = "test-key-123"


class FakeResponse:
    def __init__(self, payload=None, status=200):
        self._payload = payload
        self.status_code = status

    def json(self):
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


def workflow(top="", confidence=0.0, predictions=None):
    return {"outputs": [{"predictions": {
        "top": top, "confidence": confidence, "predictions": predictions or [],
        "prediction_type": "classification"}}]}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("ROBOFLOW_API_KEY", KEY)
    return api.create_app().test_client()


def post_image(client, data=PNG, name="mouth.png"):
    return client.post("/predict", data={"file": (io.BytesIO(data), name)},
                       content_type="multipart/form-data")


def stub_roboflow(monkeypatch, response=None, exc=None):
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
        if exc:
            raise exc
        return response

    monkeypatch.setattr(api.requests, "post", fake_post)
    return calls


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_predict_success_returns_percentage(client, monkeypatch):
    calls = stub_roboflow(monkeypatch, FakeResponse(workflow("CANCER", 0.9312)))
    resp = post_image(client)
    assert resp.status_code == 200
    assert resp.get_json() == {"label": "CANCER", "confidence": 93.12}
    # key goes in the header, image is sent as base64
    assert calls[0]["headers"]["Authorization"] == f"Bearer {KEY}"
    assert calls[0]["json"]["inputs"]["image"]["type"] == "base64"
    assert KEY not in resp.get_data(as_text=True)


def test_falls_back_to_best_prediction_when_top_missing(client, monkeypatch):
    preds = [{"class": "benign", "confidence": 0.2}, {"class": "malignant", "confidence": 0.7}]
    stub_roboflow(monkeypatch, FakeResponse(workflow("", 0.0, preds)))
    assert post_image(client).get_json() == {"label": "malignant", "confidence": 70.0}


def test_empty_result_is_unknown(client, monkeypatch):
    stub_roboflow(monkeypatch, FakeResponse(workflow()))
    assert post_image(client).get_json() == {"label": "Unknown", "confidence": 0.0}


def test_renamed_workflow_output_still_parsed(client, monkeypatch):
    payload = {"outputs": [{"my_output": {"top": "NON CANCER", "confidence": 0.5}}]}
    stub_roboflow(monkeypatch, FakeResponse(payload))
    assert post_image(client).get_json() == {"label": "NON CANCER", "confidence": 50.0}


def test_missing_file_is_400(client):
    assert client.post("/predict", data={}).status_code == 400


def test_empty_file_is_400(client):
    assert post_image(client, data=b"").status_code == 400


def test_non_image_is_415_and_not_sent_upstream(client, monkeypatch):
    calls = stub_roboflow(monkeypatch, FakeResponse(workflow("CANCER", 1)))
    resp = post_image(client, data=b"%PDF-1.7 not an image", name="x.png")
    assert resp.status_code == 415
    assert calls == []


def test_oversized_upload_is_413(monkeypatch):
    monkeypatch.setenv("ROBOFLOW_API_KEY", KEY)
    monkeypatch.setenv("MAX_UPLOAD_MB", "0.001")
    small = api.create_app().test_client()
    assert post_image(small, data=PNG + b"\x00" * 5000).status_code == 413


def test_missing_key_is_500_without_calling_upstream(monkeypatch):
    monkeypatch.delenv("ROBOFLOW_API_KEY", raising=False)
    calls = stub_roboflow(monkeypatch, FakeResponse(workflow("CANCER", 1)))
    resp = post_image(api.create_app().test_client())
    assert resp.status_code == 500
    assert calls == []


def test_upstream_timeout_is_504(client, monkeypatch):
    stub_roboflow(monkeypatch, exc=requests.Timeout())
    assert post_image(client).status_code == 504


def test_upstream_connection_error_is_502(client, monkeypatch):
    stub_roboflow(monkeypatch, exc=requests.ConnectionError())
    assert post_image(client).status_code == 502


def test_upstream_http_error_is_502(client, monkeypatch):
    stub_roboflow(monkeypatch, FakeResponse({"message": "Unauthorized"}, status=401))
    resp = post_image(client)
    assert resp.status_code == 502
    assert "Unauthorized" not in resp.get_data(as_text=True)


@pytest.mark.parametrize("payload", [{}, {"outputs": []}, {"outputs": [{"x": 1}]}])
def test_malformed_upstream_response_is_502(client, monkeypatch, payload):
    stub_roboflow(monkeypatch, FakeResponse(payload))
    assert post_image(client).status_code == 502
