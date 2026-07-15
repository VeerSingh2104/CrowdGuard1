import json
import paho.mqtt.client as mqtt

from camera.config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC

client = mqtt.Client()

client.connect(MQTT_BROKER, MQTT_PORT)

client.loop_start()


def publish(payload):

    client.publish(
        MQTT_TOPIC,
        json.dumps(payload)
    )