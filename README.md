# Skoroboard Edge Pipeline Demo

Dummy edge workload for testing Skoroboard GitHub build, deployment, container controls, and Asset Health prediction ingestion.

The container simulates this edge pipeline:

1. Data acquisition from a vibration sensor/PLC.
2. Local storage/buffering.
3. ML inference for anomaly detection.
4. MQTT publish log line.
5. Prediction delivery back to Skoroboard Asset Health.

## Run Locally

```bash
docker build -t skoro-edge-pipeline-demo:local .
docker run --rm \
  -e SERVER_HOST=https://192.168.1.107 \
  -e PUBLISH_INTERVAL=5 \
  skoro-edge-pipeline-demo:local
```

Open Asset Health in Skoroboard and select `Vibration Sensor`. A live prediction tile should update with messages such as `Medium defect detected`.

## Use With Skoroboard

Push this folder to a GitHub repository, then in Skoroboard:

1. Create an application named `Edge Pipeline Demo`.
2. Build from GitHub using the repository URL.
3. Use Dockerfile path `./Dockerfile`.
4. Build platform `linux/arm64` for Raspberry Pi.
5. Add release environment variables:

```text
SERVER_HOST=https://192.168.1.107
ASSET_NAME=Vibration Sensor
ASSET_TAG=hochschule_stralsund.haus_20.clean_room.vibration_sensor.vibration
MQTT_TOPIC=skoroboard/assets/vibration-sensor/predictions
PUBLISH_INTERVAL=5
```

If `ASSET_HEALTH_INGEST_TOKEN` is configured on the backend, add the same value as an environment variable for the container.

After deployment, go to the device detail page to start, stop, restart, remove, or view logs for the running container.
