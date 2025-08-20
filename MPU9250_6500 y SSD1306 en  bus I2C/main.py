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

# ---- Lecturas ----
def read_accel():
    data = read_bytes(MPU9250_ADDR, ACCEL_XOUT_H, 6)
    x = int.from_bytes(data[0:2], 'big', True)
    y = int.from_bytes(data[2:4], 'big', True)
    z = int.from_bytes(data[4:6], 'big', True)
    return (x/16384.0, y/16384.0, z/16384.0)

def read_gyro():
    data = read_bytes(MPU9250_ADDR, GYRO_XOUT_H, 6)
    x = int.from_bytes(data[0:2], 'big', True)
    y = int.from_bytes(data[2:4], 'big', True)
    z = int.from_bytes(data[4:6], 'big', True)
    return (x/131.0, y/131.0, z/131.0)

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

    return (x * 0.15, y * 0.15, z * 0.15)  # µT aprox

# ---- Loop principal ----
while True:
    ax, ay, az = read_accel()
    gx, gy, gz = read_gyro()
    mx, my, mz = read_mag() 

    #accel = "A:x{:.2f} y{:.2f} z{:.2f}".format(ax, ay, az)
    gyro =  "G:x{:.2f} y{:.2f} z{:.2f}".format(gx, gy, gz)
    ##print("Accel[g]:  x={:.2f}, y={:.2f}, z={:.2f}".format(ax, ay, az))
    print("Gyro[°/s]: x={:.2f}, y={:.2f}, z={:.2f}".format(gx, gy, gz))
    #magnet ="M:x{:.2f} y{:.2f} z{:.2f}".format(mx, my, mz)
    mag_x = "X {:.2f}".format(mx)
    mag_y = "Y {:.2f}".format(my)
    mag_z = "Z {:.2f}".format(mz)
    
    display.fill(0)
    display.text("MAGNETR-AK8963" , 0, 4, 1)
    display.text(mag_x , 0, 18, 1)
    display.text(mag_y , 0, 32, 1)
    display.text(mag_z , 0, 46, 1)
    display.show()
    
    if mx is not None:
    #    print("Mag[µT]:   x={:.2f}, y={:.2f}, z={:.2f}".format(mx, my, mz))
        print(f"{mx},  {my}, {mz}")
    else:
        print("Mag:       No data")

    time.sleep(1)  # usa 1s en vez de 5s para probar más rápido
