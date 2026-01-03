import sys
import uselect

class Commander:
    """
    Handles serial communication and maintains the target state for the robot.
    """
    def __init__(self):
        self.poller = uselect.poll()
        self.poller.register(sys.stdin, uselect.POLLIN)
        
        # Private internal state
        self._l_speed = 0.0
        self._r_speed = 0.0
        self._buffer = ""

    @property
    def left_target_speed(self):
        """Returns the current target speed for the left motor."""
        return self._l_speed

    @property
    def right_target_speed(self):
        """Returns the current target speed for the right motor."""
        return self._r_speed

    def update(self):
        """Non-blocking check for new serial commands."""
        if self.poller.poll(0):
            char = sys.stdin.read(1)
            if char == '\n':
                self._parse(self._buffer)
                self._buffer = ""
            else:
                self._buffer += char

    def _parse(self, line):
        """Parses protocol format 'v:left;right'."""
        try:
            line = line.strip()
            if not line.startswith("v:"):
                return
            
            _, values = line.split(":")
            l_val, r_val = values.split(";")
            
            self._l_speed = float(l_val)
            self._r_speed = float(r_val)
        except Exception as e:
            print("SERIAL_ERR:", e)