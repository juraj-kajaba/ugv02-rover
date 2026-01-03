from motor import Motor
from encoder import Encoder
from pid import PIDController
import micropython

class MotorController:
    # PID and Configuration constants remain the same
    GAIN_KP, GAIN_KI, GAIN_KD = 25.0, 90.0, 0.0
    OUTPUT_LIMIT_PWM = 100

    CONFIGS = {
        "left": {"pwm_pin": 25, "in1_pin": 21, "in2_pin": 17, "enc_a": 35, "enc_b": 34},
        "right": {"pwm_pin": 26, "in1_pin": 22, "in2_pin": 23, "enc_a": 27, "enc_b": 16}
    }

    def __init__(self, side, commander):
        self.side = side
        self.commander = commander 
        
        cfg = self.CONFIGS[side]
        self.motor = Motor(cfg["pwm_pin"], cfg["in1_pin"], cfg["in2_pin"])
        self.encoder = Encoder(cfg["enc_a"], cfg["enc_b"])
        self.pid = PIDController(self.GAIN_KP, self.GAIN_KI, self.GAIN_KD, self.OUTPUT_LIMIT_PWM)
        
        self.current_speed = 0.0

    @micropython.native
    def update_state(self, dt):
        """Sense-Think-Act cycle with explicit getter access."""
        
        # Fetching target speed using the new named getters
        if self.side == "left":
            target = self.commander.left_target_speed
        else:
            target = self.commander.right_target_speed
        
        # Synchronize target to PID
        if target == 0 and self.pid.setpoint != 0:
            self.pid.reset()
        self.pid.setpoint = target

        # Control Loop
        self.current_speed = self.encoder.get_speed()
        pwm = self.pid.calculate(self.current_speed, dt)
        self.motor.set_power(pwm)

    def stop(self):
        self.motor.stop()