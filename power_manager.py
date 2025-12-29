
from ina219 import INA219


class PowerManager:
    """Manages power monitoring via INA219 sensor."""
    
    def __init__(self, i2c, addr=0x42, shunt_factor=10, min_voltage=10.6, max_voltage=12.6):
        """
        Initialize PowerManager.
        
        Args:
            i2c: I2C instance (pre-configured)
            addr: INA219 I2C address (default 0x42)
            shunt_factor: Multiplier for current (default 10, for 0.01 Ohm shunt)
            min_voltage: Minimum battery voltage for 0% (default 10.6V for 3S)
            max_voltage: Maximum battery voltage for 100% (default 12.6V for 3S)
        """
        self.ina = INA219(i2c, addr=addr)
        self.ina.set_calibration_32V_2A()
        self.shunt_factor = shunt_factor
        self.min_voltage = min_voltage
        self.max_voltage = max_voltage
    
    @property
    def current(self):
        """Get current in mA."""
        return self.ina.current * self.shunt_factor
    
    @property
    def bus_voltage(self):
        """Get bus voltage in volts."""
        return self.ina.bus_voltage
    
    @property
    def percentage(self):
        """Get battery percentage (0-100)."""
        voltage = self.bus_voltage
        return max(0, min(100, (voltage - self.min_voltage) / (self.max_voltage - self.min_voltage) * 100))

    @property
    def is_critical(self):
        """Check if battery voltage is below critical threshold."""
        voltage = self.bus_voltage
        return voltage < self.min_voltage

# Example usage
# if __name__ == "__main__":
#     import time
#     from machine import I2C, Pin
    
#     i2c = I2C(0, scl=Pin(33), sda=Pin(32))
#     pm = PowerManager(i2c)
    
#     while True:
#         print("{:.0f} mA  {:.2f} V {:.0f}%".format(pm.current, pm.bus_voltage, pm.percentage))
#         time.sleep(1)