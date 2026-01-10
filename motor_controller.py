from motor import Motor
from encoder import Encoder
from pid import PIDController
import micropython

class MotorController:
    # Default Initial Values
    DEFAULT_KP, DEFAULT_KI, DEFAULT_KD = 50.0, 2000.0, 0.0
    OUTPUT_LIMIT_PWM = 100

    SPEED_WINDOW_SIZE = 3  # Number of samples for moving average

    CONFIGS = {
        "left": {"pwm_pin": 25, "in1_pin": 21, "in2_pin": 17, "enc_a": 34, "enc_b": 35, "cnt_id": 0},
        "right": {"pwm_pin": 26, "in1_pin": 22, "in2_pin": 23, "enc_a": 16, "enc_b": 27, "cnt_id": 1}
    }

    def __init__(self, side, commander):
        self.side = side
        self.commander = commander 
        
        cfg = self.CONFIGS[side]
        self.motor = Motor(cfg["pwm_pin"], cfg["in1_pin"], cfg["in2_pin"])
        self.encoder = Encoder(cfg["cnt_id"], cfg["enc_a"], cfg["enc_b"])
        
        # Each instance now has its own unique PID object
        self.pid = PIDController(
            self.DEFAULT_KP, 
            self.DEFAULT_KI, 
            self.DEFAULT_KD, 
            self.OUTPUT_LIMIT_PWM
        )
        
        self.current_speed = 0.0
        self.current_ticks = 0
        self.last_ticks = 0  
        self._pid_enabled = False

        # Initialize buffer for Moving Average
        self.speed_buffer = [0.0] * self.SPEED_WINDOW_SIZE
        self.buffer_index = 0


    def _get_filtered_speed(self, raw_speed):
        """Calculates the Simple Moving Average (SMA) of the speed."""
        self.speed_buffer[self.buffer_index] = raw_speed
        self.buffer_index = (self.buffer_index + 1) % self.SPEED_WINDOW_SIZE
        return sum(self.speed_buffer) / self.SPEED_WINDOW_SIZE        


    # --- GETTERS & SETTERS FOR GAINS ---

    def get_gains(self):
        """Returns the current gains as a tuple (Kp, Ki, Kd)."""
        return (self.pid.kp, self.pid.ki, self.pid.kd)


    def set_gains(self, kp, ki, kd):
        """Updates all PID gains for this specific motor instance."""
        self.pid.kp = kp
        self.pid.ki = ki
        self.pid.kd = kd
        # Note: We don't necessarily need to reset the PID here, 
        # but it helps prevent jumps if the change is massive.

    # --- PROPERTIES ---
    @property
    def current_pwm(self):
        """Returns the last calculated output for monitoring."""
        if not self.pid_enabled:
            return self.manual_pwm
        else:
            return self.pid.p_out + self.pid.i_out + self.pid.d_out


    @property
    def current_delta_ticks(self):
        """Returns the change in encoder ticks since last update."""
        return self.current_ticks - self.last_ticks


    @property
    def target_speed(self):
        """Returns the target speed for this motor."""
        if self.side == "left":
            target = self.commander.left_target_speed
        else:
            target = self.commander.right_target_speed

        return target


    @property
    def pid_enabled(self):
        """Getter for the PID state."""
        return self._pid_enabled

    @pid_enabled.setter
    def pid_enabled(self, value):
        """Setter that handles resetting the controller state when toggled."""
        self._pid_enabled = bool(value)
        # Always reset PID when toggling to prevent integral windup from 
        # previous states affecting the new mode.
        self.pid.reset()


    def set_manual_pwm(self, pwm_value):
        """Disables PID and sets a direct PWM duty cycle."""
        self.pid_enabled = False # Uses the setter above
        self.manual_pwm = max(min(pwm_value, self.OUTPUT_LIMIT_PWM), -self.OUTPUT_LIMIT_PWM)   
         

    # --- CONTROL LOOP ---
    @micropython.native
    def update_state(self, dt):
        """Sense-Think-Act cycle with instance-specific PID logic."""
        
        target = self.target_speed

        self.pid.setpoint = target

        # Get raw data and apply filtering
        raw_instant_speed = self.encoder.get_speed()
        self.current_speed = self._get_filtered_speed(raw_instant_speed)

        self.last_ticks = self.current_ticks
        self.current_ticks = self.encoder.get_position()

        if not self.pid_enabled:
            # Direct PWM Control Mode
            self.motor.set_power(self.manual_pwm)
        elif target == 0:
            # PID Enabled but Target is Zero: Stop Motor
            self.stop()
        else:
            pwm = self.pid.calculate(self.current_speed, dt)
            self.motor.set_power(pwm)        


    def stop(self):
        """
        Stops the motor and resets the PID controller.
        """
        self.motor.stop()
        self.pid.reset()