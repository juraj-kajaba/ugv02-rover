from machine import I2C, Pin
import ssd1306
import time

# I2C Setup with your confirmed pins 32 and 33
i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=400000)
# Height is changed to 32
oled = ssd1306.SSD1306_I2C(128, 32, i2c, addr=0x3c)

def clear_oled():
    oled.fill(0)
    oled.show()
def update_ui(line1, line2, line3, v, ma):
    oled.fill(0) 
    
    # 8-pixel spacing (0, 8, 16, 24)
    oled.text(line1, 0, 0, 1)   # Line 1
    oled.text(line2, 0, 8, 1)   # Line 2
    oled.text(line3, 0, 16, 1)  # Line 3
    
    # Line 4: Battery Status (Voltage and mA)
    # Compact format to fit the narrow screen
    batt_status = f"BAT: {v:.1f}V {int(ma)}mA"
    oled.text(batt_status, 0, 24, 1)
    
    oled.show()

# Example Loop
try:
    # while True:
    # These values would come from your INA219 sensor
    volts = 12.1
    amps = 85
    
    update_ui("SYS: ACTIVE", "MOT: STOPPED", "DIR: N/A", volts, amps)
    time.sleep(5)

    clear_oled()
except KeyboardInterrupt:
    oled.fill(0)
    oled.show()