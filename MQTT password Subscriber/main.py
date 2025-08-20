import time
from umqtt.simple import MQTTClient

# --- Configuración MQTT ---
MQTT_BROKER = "192.168.235.98"   # IP de tu laptop/servidor Mosquitto
MQTT_PORT = 1883
MQTT_USER = "usuario1"
MQTT_PASSWORD = "alvaro"
MQTT_TOPIC = b"testTopic"

# --- Función callback cuando llega un mensaje ---
def callback(topic, msg):
    print("Mensaje recibido en el topic:", topic.decode())
    print("Contenido:", msg.decode())

# --- Configurar cliente MQTT ---
client = MQTTClient(
    client_id="esp32_sub",
    server=MQTT_BROKER,
    port=MQTT_PORT,
    user=MQTT_USER,
    password=MQTT_PASSWORD
)

client.set_callback(callback)
client.connect()
print("Conectado al broker MQTT")

# --- Suscripción ---
client.subscribe(MQTT_TOPIC)
print("Suscrito al topic:", MQTT_TOPIC.decode())

# --- Bucle principal ---
try:
    while True:
        client.wait_msg()   # Espera bloqueante hasta que llegue un mensaje
        # client.check_msg()  # (opcional: versión no bloqueante si usas más tareas)
except KeyboardInterrupt:
    print("Desconectando...")
    client.disconnect()
