from umqtt.simple import MQTTClient
import time

# --- Configuración MQTT ---
MQTT_BROKER = "192.168.235.98"   # IP de tu laptop o servidor con Mosquitto
MQTT_PORT = 1883
MQTT_USER = "usuario1"
MQTT_PASSWORD = "alvaro"
MQTT_TOPIC = b"testTopic"

# --- Conectar al broker MQTT ---
client = MQTTClient(
    client_id="esp32_client",      # Nombre único del cliente
    server=MQTT_BROKER,
    port=MQTT_PORT,
    user=MQTT_USER,
    password=MQTT_PASSWORD
)

client.connect()
print("Conectado al broker MQTT")

# --- Publicar cada 5 segundos ---
try:
    while True:
        mensaje = "Hola mundo desde ESP32"
        client.publish(MQTT_TOPIC, mensaje)
        print("Publicado:", mensaje)
        time.sleep(5)
except KeyboardInterrupt:
    print("Desconectando...")
    client.disconnect()
