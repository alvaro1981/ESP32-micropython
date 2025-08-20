from umqtt.simple import MQTTClient
import time

# Direccion tu laptop con Mosquitto
MQTT_BROKER = "192.168.235.98"
MQTT_TOPIC = b"testTopic"

# Crear cliente MQTT
client = MQTTClient("Esp32_pub", MQTT_BROKER)
client.connect()

try:
    while True:
        msg=b'hello fucking world'
        client.publish(MQTT_TOPIC, msg)
        time.sleep(5)
except KeyBoardInterrupt:
    pass

client.disconnect()