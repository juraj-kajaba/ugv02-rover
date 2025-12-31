class PIDController:
    def __init__(self, kp, ki, kd, max_out=100):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.max_out = max_out
        
        self.setpoint = 0.0
        self.integral = 0.0
        self.last_error = 0.0
        
    def calculate(self, current_val, dt):
        error = self.setpoint - current_val
        
        # Proportional term
        p_term = self.kp * error
        
        # Integral term with Anti-Windup
        self.integral += error * dt
        i_term = self.ki * self.integral
        i_term = max(min(i_term, self.max_out), -self.max_out)
        
        # Derivative term
        d_term = self.kd * (error - self.last_error) / dt if dt > 0 else 0
        
        self.last_error = error
        
        # Final output limited to PWM range
        output = p_term + i_term + d_term
        return max(min(output, self.max_out), -self.max_out)