import time
from umqtt.simple import MQTTClient
from machine import Pin, I2C
import ssd1306

# using default address 0x3C
# configuracion los gpio para la interfaz I2C del esp32
i2c = I2C(sda=Pin(21), scl=Pin(22))
display = ssd1306.SSD1306_I2C(128, 64, i2c)

# --- Configuración MQTT ---
MQTT_BROKER = "192.168.235.98"   # IP de tu laptop/servidor Mosquitto
MQTT_PORT = 1883
MQTT_USER = "usuario1"
MQTT_PASSWORD = "alvaro"
MQTT_TOPIC = b"testTopic"

# --- Función callback cuando llega un mensaje ---
def callback(topic, msg):
  #  print("Mensaje recibido en el topic:", topic.decode())
  #  print("Contenido:", msg.decode())
    display.fill(0)
    publish = msg.decode()
    print(publish)
    display.text(publish, 0, 0, 1)
    display.show()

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

