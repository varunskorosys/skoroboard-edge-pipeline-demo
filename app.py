import json
import math
import os
import random
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone


SERVER_HOST = os.getenv("SERVER_HOST", "https://192.168.1.107").rstrip("/")
ASSET_ID = os.getenv("ASSET_ID", "")
ASSET_NAME = os.getenv("ASSET_NAME", "Vibration Sensor")
ASSET_TAG = os.getenv("ASSET_TAG", "hochschule_stralsund.haus_20.clean_room.vibration_sensor.vibration")
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "skoroboard/assets/vibration-sensor/predictions")
SOURCE = os.getenv("SOURCE", "edge-pipeline-demo")
INTERVAL = float(os.getenv("PUBLISH_INTERVAL", "5"))
TOKEN = os.getenv("ASSET_HEALTH_INGEST_TOKEN", "")


def acquire_sample(step: int) -> dict:
    base = 0.22 + 0.03 * math.sin(step / 4)
    impulse = 0.18 if step % 7 in (0, 1) else 0.04
    noise = random.uniform(-0.015, 0.02)
    rms = max(0.05, base + impulse + noise)
    kurtosis = 3.2 + rms * 7.4 + random.uniform(-0.2, 0.35)
    crest = 4.2 + rms * 5.8 + random.uniform(-0.2, 0.2)
    return {
        "rms": round(rms, 3),
        "kurtosis": round(kurtosis, 2),
        "crest_factor": round(crest, 2),
        "temperature_c": round(32 + rms * 8 + random.uniform(-0.4, 0.6), 1),
    }


def classify(features: dict) -> dict:
    if features["kurtosis"] >= 7.0 or features["rms"] >= 0.48:
        return {
            "condition": "high_defect_detected",
            "severity": "high",
            "confidence": 0.91,
            "message": "High defect detected",
        }
    if features["kurtosis"] >= 5.0 or features["rms"] >= 0.34:
        return {
            "condition": "medium_defect_detected",
            "severity": "medium",
            "confidence": 0.84,
            "message": "Medium defect detected",
        }
    return {
        "condition": "healthy",
        "severity": "healthy",
        "confidence": 0.76,
        "message": "Healthy vibration signature",
    }


def post_prediction(payload: dict) -> None:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{SERVER_HOST}/api/asset-health/predictions",
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    if TOKEN:
        req.add_header("X-Asset-Token", TOKEN)

    context = ssl._create_unverified_context()
    with urllib.request.urlopen(req, timeout=10, context=context) as response:
        response.read()


def main() -> None:
    print("Skoroboard edge pipeline demo started")
    print(f"server={SERVER_HOST} asset={ASSET_NAME} topic={MQTT_TOPIC}")

    step = 0
    while True:
        features = acquire_sample(step)
        prediction = classify(features)
        payload = {
            **features,
            **prediction,
            "equipment_id": ASSET_ID or None,
            "asset_name": ASSET_NAME,
            "asset_tag": ASSET_TAG,
            "mqtt_topic": MQTT_TOPIC,
            "source": SOURCE,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        print(f"[acquisition] rms={features['rms']} kurtosis={features['kurtosis']} crest={features['crest_factor']}")
        print(f"[storage] buffered sample #{step}")
        print(f"[ml] {prediction['message']} confidence={prediction['confidence']}")
        print(f"[mqtt] publish {MQTT_TOPIC}: {json.dumps(payload)}")

        try:
            post_prediction(payload)
            print("[skoroboard] prediction delivered")
        except urllib.error.URLError as exc:
            print(f"[skoroboard] delivery failed: {exc}")

        step += 1
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
