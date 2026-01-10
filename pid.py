class PIDController:
    def __init__(self, kp, ki, kd, max_out=100):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.max_out = max_out
        
        self.setpoint = 0.0
        self.integral = 0.0
        self.last_error = 0.0
        
        # Monitoring variables (Read-only from outside)
        self.p_out = 0.0
        self.i_out = 0.0
        self.d_out = 0.0
        self.error = 0.0
        
    def reset(self):
        """Resets the internal state of the controller."""
        self.integral = 0.0
        self.last_error = 0.0
        self.p_out = 0.0
        self.i_out = 0.0
        self.d_out = 0.0
        self.error = 0.0

    def calculate(self, current_val, dt):
        self.error = self.setpoint - current_val
        
        # 1. Proportional term
        self.p_out = self.kp * self.error
        
        # 2. Integral term with Anti-Windup
        self.integral += self.error * dt
        self.i_out = self.ki * self.integral
        self.i_out = max(min(self.i_out, self.max_out), -self.max_out)
        
        # 3. Derivative term
        if dt > 0:
            self.d_out = self.kd * (self.error - self.last_error) / dt
        else:
            self.d_out = 0
            
        self.last_error = self.error
        
        # Final output calculation
        output = self.p_out + self.i_out + self.d_out
        
        # Clamp final output to PWM range
        return max(min(output, self.max_out), -self.max_out)