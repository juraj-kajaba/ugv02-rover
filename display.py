from machine import I2C, Pin
import ssd1306
from power_manager import PowerManager


class DisplayManager:
    """Manages OLED display with power monitoring integration."""
    
    def __init__(self, i2c, oled_addr, power_manager=None):
        """
        Initialize DisplayManager.
        
        Args:
            i2c: I2C instance (pre-configured)
            oled_addr: OLED I2C address (default 0x3c)
            power_manager: PowerManager instance (created if None)
        """
      
        self.oled = ssd1306.SSD1306_I2C(128, 32, i2c, addr=oled_addr)
        
        # Use provided PowerManager (no auto-creation)
        self.power_manager = power_manager
        
        # Line properties
        self._line1 = ""
        self._line2 = ""
        self._line3 = ""
    
    @property
    def line1(self):
        """Get line 1 text."""
        return self._line1
    
    @line1.setter
    def line1(self, value):
        """Set line 1 text."""
        self._line1 = str(value)
    
    @property
    def line2(self):
        """Get line 2 text."""
        return self._line2
    
    @line2.setter
    def line2(self, value):
        """Set line 2 text."""
        self._line2 = str(value)
    
    @property
    def line3(self):
        """Get line 3 text."""
        return self._line3
    
    @line3.setter
    def line3(self, value):
        """Set line 3 text."""
        self._line3 = str(value)
    
    @property
    def line4(self):
        """Get formatted line 4 with battery status from PowerManager (if available)."""
        if self.power_manager is None:
            return ""
        
        current = self.power_manager.current
        voltage = self.power_manager.bus_voltage
        percentage = self.power_manager.percentage
        return f"{voltage:.1f}V {int(current)}mA {percentage:.0f}%"
    
    def oledUpdate(self):
        """Update the OLED display with current line values."""
        self.oled.fill(0)
        
        # 8-pixel spacing for 32-pixel tall display
        self.oled.text(self.line1, 0, 0, 1)    # Line 1 at y=0
        self.oled.text(self.line2, 0, 8, 1)    # Line 2 at y=8
        self.oled.text(self.line3, 0, 16, 1)   # Line 3 at y=16
        self.oled.text(self.line4, 0, 25, 1)   # Line 4 at y=24
        
        self.oled.show()


# Example usage
# if __name__ == "__main__":
#     import time
    
#     display = DisplayManager()
    
#     try:
#         while True:
#             display.line1 = "MODE: TELEOP"
#             display.line2 = "DIST: 120cm"
#             display.line3 = "ENCODER: 452"
            
#             display.oledUpdate()
#             time.sleep(1)
#     except KeyboardInterrupt:
#         display.oled.fill(0)
#         display.oled.show()