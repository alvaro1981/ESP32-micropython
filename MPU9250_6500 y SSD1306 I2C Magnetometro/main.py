from machine import Pin, I2C
import time
import ssd1306

# Direcciones I2C
MPU9250_ADDR = 0x68
AK8963_ADDR  = 0x0C  # Magnetómetro interno

# Registros importantes
PWR_MGMT_1   = 0x6B
ACCEL_XOUT_H = 0x3B
GYRO_XOUT_H  = 0x43
INT_PIN_CFG  = 0x37

# Inicializar I2C en ESP32 (GPIO21=SDA, GPIO22=SCL)
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

# using default address 0x3C
display = ssd1306.SSD1306_I2C(128, 64, i2c)

def write_byte(addr, reg, data):
    i2c.writeto_mem(addr, reg, bytes([data]))

def read_bytes(addr, reg, n):
    return i2c.readfrom_mem(addr, reg, n)

# ---- Inicializar MPU9250 ----
write_byte(MPU9250_ADDR, PWR_MGMT_1, 0)   # Quitar sleep
write_byte(MPU9250_ADDR, INT_PIN_CFG, 0x02)  # Bypass I2C para acceder a mag

# ---- Inicializar magnetómetro AK8963 ----
def init_mag():
    # Power down
    write_byte(AK8963_ADDR, 0x0A, 0x00)
    time.sleep(0.01)

    # Fuse ROM access (podría usarse para calibración, opcional)
    write_byte(AK8963_ADDR, 0x0A, 0x0F)
    time.sleep(0.01)

    # Power down otra vez
    write_byte(AK8963_ADDR, 0x0A, 0x00)
    time.sleep(0.01)

    # Modo continuo 2 (100 Hz), salida 16-bit
    write_byte(AK8963_ADDR, 0x0A, 0x16)
    time.sleep(0.01)

init_mag()

def to_signed_16bit(value):
    """Convierte un entero de 16 bits a su representación con signo"""
    if value & 0x8000:        # Si el bit 15 está en 1 → número negativo
        return value - 0x10000
    else:
        return value


def read_mag():
    st1 = read_bytes(AK8963_ADDR, 0x02, 1)[0]
    if not (st1 & 0x01):
        return (None, None, None)

    data = read_bytes(AK8963_ADDR, 0x03, 7)  # incluye ST2
    x = int.from_bytes(data[0:2], 'little', True)
    y = int.from_bytes(data[2:4], 'little', True)
    z = int.from_bytes(data[4:6], 'little', True)
    st2 = data[6]

    if st2 & 0x08:  # Overflow
        return (None, None, None)
    
    return (x, y, z)  # µT aprox
    #return (x * 0.15, y * 0.15, z * 0.15)  # µT aprox

# ---- Loop principal ----
while True:
    
    mx, my, mz = read_mag() 
    
    if mx is not None:
    #    print("Mag[µT]:   x={:.2f}, y={:.2f}, z={:.2f}".format(mx, my, mz))
        print(f" x={mx}, y={my}, z={mz}")
        
        mx = f'X {to_signed_16bit(mx) * 0.15 :.2f}'
        my = f'Y {to_signed_16bit(my) * 0.15 :.2f}'
        mz = f'Z {to_signed_16bit(mz) * 0.15 :.2f}'
    
        display.fill(0)
        display.text("MAGNETR-AK8963" , 0, 4, 1)
        display.text(mx , 0, 18, 1)
        display.text(my , 0, 32, 1)
        display.text(mz , 0, 46, 1)
        display.show()
    else:
        print("Mag:       No data")


    time.sleep(1)  # usa 1s en vez de 5s para probar más rápido

