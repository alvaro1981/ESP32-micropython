from machine import Pin, I2C
import time
import ssd1306
# Direcciones I2C
MPU9250_ADDR = 0x68

# Registros importantes
PWR_MGMT_1   = 0x6B
ACCEL_XOUT_H = 0x3B
INT_PIN_CFG  = 0x37

# Inicializar I2C en ESP32 (GPIO21=SDA, GPIO22=SCL)
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

# using default address 0x3C
display = ssd1306.SSD1306_I2C(128, 64, i2c)

def write_byte(addr, reg, data):
    i2c.writeto_mem(addr, reg, bytes([data]))

def read_bytes(addr, reg, n):
    return i2c.readfrom_mem(addr, reg, n)

def to_signed_16bit(value):
    """Convierte un entero de 16 bits a su representación con signo"""
    if value & 0x8000:        # Si el bit 15 está en 1 → número negativo
        return value - 0x10000
    else:
        return value

# ---- Inicializar MPU9250 ----
write_byte(MPU9250_ADDR, PWR_MGMT_1, 0)   # Quitar sleep
write_byte(MPU9250_ADDR, INT_PIN_CFG, 0x02)  # Bypass I2C para acceder a mag

# ---- Lecturas ----
def read_accel():
    data = read_bytes(MPU9250_ADDR, ACCEL_XOUT_H, 6)
    x = int.from_bytes(data[0:2], 'big', True)
    y = int.from_bytes(data[2:4], 'big', True)
    z = int.from_bytes(data[4:6], 'big', True)
    #return (x/16384.0, y/16384.0, z/16384.0)
    return (x, y, z)

# ---- Loop principal ----
while True:
    ax, ay, az = read_accel()

    print(f"Accel:  x={ax}, y={ay}, z={az}")
    accel_x = f'X {to_signed_16bit(ax) / 16384.0:.2f}'  
    accel_y = f'Y {to_signed_16bit(ay) / 16384.0:.2f}'
    accel_z = f'Z {to_signed_16bit(az) / 16384.0:.2f}'
    
    display.fill(0)
    display.text("ACCELEROMETER" , 0, 4, 1)
    display.text(accel_x , 0, 18, 1)
    display.text(accel_y , 0, 32, 1)
    display.text(accel_z, 0, 46, 1)
    display.show()
    time.sleep(0.5)  # usa 1s en vez de 5s para probar más rápido

