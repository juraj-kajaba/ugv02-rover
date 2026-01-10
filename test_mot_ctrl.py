import time
from motor_controller import MotorController

# Mock Commander to satisfy the MotorController constructor
class SimpleConfig:
    def __init__(self):
        self.left_target_speed = 0.0
        self.right_target_speed = 0.0        

def run_simple_test():
    cfg = SimpleConfig()
    
    # Initialize controllers
    left = MotorController("left", cfg)
    right = MotorController("right", cfg)

    
    # Disable PID to send raw PWM
    left.pid_enabled = False
    right.pid_enabled = False

    
    # Set a safe constant power (30% of MAX_PWM)
    test_pwm = 50.0
    left.set_manual_pwm(test_pwm)
    right.set_manual_pwm(0.0)
    
    print("Testing Motors at {}% PWM...".format(test_pwm))
    print("Format: [Side] Ticks in last second | Calculated Speed")
    print("-" * 45)

    try:
        # Run for 2 seconds
        for _ in range(20):
            # Record starting positions
            start_l = left.encoder.get_position()
            start_r = right.encoder.get_position()
            
            # Wait exactly one second
            time.sleep(0.10)
            
            # Calculate deltas
            current_pos_l = left.encoder.get_position()
            delta_l = current_pos_l - start_l
            current_pos_r = right.encoder.get_position()
            delta_r = current_pos_r - start_r   

            # Get the speed calculated by your class logic (which uses dt)
            # We call update_state with dt=1.0 to refresh the internal values
            left.update_state(0.10)
            right.update_state(0.10)
            
            print("LEFT:  {:4} ticks/s | Speed: {:.2f}, Delta ticks: {:.2f}".format(delta_l, left.current_speed, left.current_delta_ticks))
            print("RIGHT: {:4} ticks/s | Speed: {:.2f}, Delta ticks: {:.2f}".format(delta_r, right.current_speed, right.current_delta_ticks))            
            print("-" * 45)

    except KeyboardInterrupt:
        pass
    finally:
        left.stop()
        right.stop()
        print("Test finished. Motors stopped.")

if __name__ == "__main__":
    run_simple_test()