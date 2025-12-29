# this is just stupid low level test
from machine import I2C, Pin
import time

class MiniINA219:
    def __init__(self, i2c, addr=0x42):
        self.i2c = i2c
        self.addr = addr
        # Inicializácia senzora na 16V rozsah
        # Zapíšeme 0x399F do registra 0x00 (Configuration)
        self.i2c.writeto_mem(self.addr, 0x00, b'\x39\x9F')

    def get_voltage(self):
        # Register 0x02: Bus Voltage
        data = self.i2c.readfrom_mem(self.addr, 0x02, 2)
        raw = (data[0] << 8) | data[1]
        # Bit 3-15 je napätie, LSB je 4mV
        return (raw >> 3) * 0.004

    def get_current_ma(self):
        # Register 0x01: Shunt Voltage
        data = self.i2c.readfrom_mem(self.addr, 0x01, 2)
        raw = (data[0] << 8) | data[1]
        # Spracovanie znamienka (2-complement)
        if raw > 32767: raw -= 65536
        # Pre 0.1 Ohm rezistor: LSB je 10uV, takže raw * 0.1 dáva mA
        return raw * 0.1

# --- TEST ---
i2c = I2C(0, scl=Pin(33), sda=Pin(32))
sensor = MiniINA219(i2c)

while True:
    v = sensor.get_voltage()
    c = sensor.get_current_ma()
    print(f"Bateria: {v:.2f}V | Odber: {c:.1f}mA")
    time.sleep(1)