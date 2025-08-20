import network
import time

WIFI_SSID = "Redmi 9"
WIFI_PASS = "alvaro81"

wifi.network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(WIFI_SSID, WIFI_PASS)
print("Conectando a Wifi ...", end="")
while not wifi.isconnected()
    time.sleep(0.5)
    print(".", end="")

print("\nConectado", wifi.ifconfig())




