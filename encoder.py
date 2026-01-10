import time
import math
from machine import Pin
import machine

# --- CONFIGURATION ---
WHEEL_DIAMETER = 0.080  # 80mm
PPR = 660  # Pulses Per Revolution


class Encoder:
    def __init__(self, cnt_id,pin_a, pin_b):
        self.pin_a = Pin(pin_a, Pin.IN, Pin.PULL_UP)
        self.pin_b = Pin(pin_b, Pin.IN, Pin.PULL_UP)
        
        self._enc = machine.Encoder(cnt_id, self.pin_a, self.pin_b, phases=2) #PCNT ESP32 hardware encoder

        # self.pulses = 0
        self.last_pulses = 0
        self.last_time_us = time.ticks_us()
        
        # Pre-calculate meters per pulse to save CPU cycles
        self.meters_per_pulse = (math.pi * WHEEL_DIAMETER) / PPR
        
        # Attach interrupts
        # self.pin_a.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._handle_irq) # using hardware encoder

    def _handle_irq(self, pin):
        """Interrupt handler to increment/decrement pulses based on phase."""
        if self.pin_a.value() == self.pin_b.value():
            self.pulses += 1
        else:
            self.pulses -= 1

    def get_position(self):
        """Returns total pulse count."""
        # return self.pulses
        return self._enc.value()

    def get_speed(self):
        """
        Calculates and returns the current velocity in meters per second (m/s).
        Call this at a regular interval (e.g., every 20ms).
        """
        current_time_us = time.ticks_us()
        # current_pulses = self.pulses
        current_pulses = self._enc.value()
        
        # Calculate time difference in seconds
        dt = time.ticks_diff(current_time_us, self.last_time_us) / 1_000_000.0
        
        if dt <= 0:
            return 0.0
            
        # Calculate pulse difference
        dp = current_pulses - self.last_pulses
        
        # Calculate velocity: (pulses * meters_per_pulse) / seconds
        velocity = (dp * self.meters_per_pulse) / dt
        
        # Update state for next call
        self.last_pulses = current_pulses
        self.last_time_us = current_time_us
        
        return velocity

    def reset(self):
        """Resets pulse counter and timing."""
        # self.pulses = 0
        self._enc.value(0)
        self.last_pulses = 0
        self.last_time_us = time.ticks_us()