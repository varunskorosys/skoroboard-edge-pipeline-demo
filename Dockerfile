FROM python:3.12-alpine

WORKDIR /app
COPY app.py .

ENV PYTHONUNBUFFERED=1
ENV SERVER_HOST=https://192.168.1.107
ENV ASSET_NAME="Vibration Sensor"
ENV ASSET_TAG=hochschule_stralsund.haus_20.clean_room.vibration_sensor.vibration
ENV MQTT_TOPIC=skoroboard/assets/vibration-sensor/predictions
ENV PUBLISH_INTERVAL=5

CMD ["python", "app.py"]
