import time
from machine import I2C, Pin
from display import DisplayManager
from power_manager import PowerManager
from motor import MotorController
from encoder import Encoder
from pid import PIDController

# --- CONFIGURATION CONSTANTS ---
LOOP_FREQ = 100            # High-speed PID target (10ms interval)
I2C_ID, SCL_PIN, SDA_PIN = 0, 33, 32
SCL_FREQ = 400000

# Motor and Encoder Pins (as per your UGV02 setup)
L_PWM, L_IN1, L_IN2 = 25, 21, 17
R_PWM, R_IN1, R_IN2 = 26, 22, 23
L_ENC_A, L_ENC_B = 35, 34
R_ENC_A, R_ENC_B = 27, 16

# PID gains: Ki is relatively high to overcome friction at 0.6 m/s
TARGET_SPEED = 0.6         # m/s target -> 0.8 is too much for right motor MAX speed can be 0.6 but maybe 0.65 for both
KP = 25.0
KI = 90.0
KD = 0.0
MAX_PWM = 100

# --- GLOBAL STATE ---
debug_loop_counter = 0

# --- INITIALIZATION ---
i2c = I2C(I2C_ID, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN), freq=SCL_FREQ)
pm = PowerManager(i2c)
display = DisplayManager(i2c, oled_addr=0x3c, power_manager=pm)

motor_l = MotorController(L_PWM, L_IN1, L_IN2)
motor_r = MotorController(R_PWM, R_IN1, R_IN2)
enc_l = Encoder(L_ENC_A, L_ENC_B)
enc_r = Encoder(R_ENC_A, R_ENC_B)


pid_l = PIDController(kp=KP, ki=KI, kd=KD, max_out=MAX_PWM)
pid_r = PIDController(kp=KP, ki=KI, kd=KD, max_out=MAX_PWM)
pid_l.setpoint = TARGET_SPEED
pid_r.setpoint = TARGET_SPEED

# --- COMPONENT METHODS ---

@micropython.native
def perform_pid_update(dt):
    """Handles encoder reading, PID calculation, and motor output with debug logs."""
    global debug_loop_counter
    
    # 1. Sense
    speed_l = enc_l.get_speed()
    speed_r = enc_r.get_speed()

    puls_l = enc_l.get_position()
    puls_r = enc_r.get_position()

    
    # 2. Think
    pwm_l = pid_l.calculate(speed_l, dt)
    pwm_r = pid_r.calculate(speed_r, dt)
    

    # 3. Act
    motor_l.set_power(pwm_l)
    motor_r.set_power(pwm_r)
    
    # 4. Debug: Print status every 1 second (100 cycles)
    debug_loop_counter += 1
    if debug_loop_counter >= 100:
        print("PID | L: {:>5.2f}m/s PWM: {:>5.1f} pls: {:.0f} | R: {:>5.2f}m/s PWM: {:>5.1f} | dt: {:.4f} pls: {:.0f}"
              .format(speed_l, pwm_l, puls_l, speed_r, pwm_r, dt, puls_r))
        debug_loop_counter = 0

def update_system_display():
    """Updates OLED display - should be called at low frequency."""
    display.line1 = "MODE: SYNC 100HZ"
    display.line2 = "SPEED: {:.2f}m/s".format(TARGET_SPEED)
    display.line3 = "BATT: {:.2f}V".format(pm.bus_voltage)
    display.oledUpdate()

def check_power_safety():
    """Monitors battery voltage."""
    if pm.is_critical:
        print("SYSTEM WARNING: LOW BATTERY ({:.2f}V)".format(pm.bus_voltage))

# --- MAIN SYNCHRONOUS EXECUTIVE ---

def main():
    # Setup precise timing
    period_us = 1_000_000 // LOOP_FREQ
    last_run = time.ticks_us()
    next_run = last_run + period_us
    
    # Non-blocking task timers
    last_display_ms = 0
    last_power_ms = 0

    print("UGV02 Initialized. Starting Main Loop at 100Hz...")

    try:
        while True:
            now = time.ticks_us()
            
            # --- PRIMARY TASK: 100Hz PID CONTROL ---
            if time.ticks_diff(now, next_run) >= 0:
                dt = time.ticks_diff(now, last_run) / 1_000_000.0
                last_run = now
                
                # Execute motor control logic
                perform_pid_update(dt)
                
                # Increment next_run to maintain frequency even if a loop is slightly late
                next_run = time.ticks_add(next_run, period_us)

            # --- SECONDARY TASKS: Low-frequency housekeeping ---
            curr_ms = time.ticks_ms()

            # Battery check every 500ms
            if time.ticks_diff(curr_ms, last_power_ms) > 500:
                check_power_safety()
                last_power_ms = curr_ms

            # Display update every 1000ms
            if time.ticks_diff(curr_ms, last_display_ms) > 1000:
                update_system_display()
                last_display_ms = curr_ms

            # Micro-sleep to prevent the REPL from freezing and save power
            time.sleep_us(100)

    except KeyboardInterrupt:
        print("\n[STOP] User interrupt received.")
    finally:
        # Final safety cleanup
        motor_l.stop()
        motor_r.stop()
        print("Motors stopped. Safe exit.")

if __name__ == "__main__":
    main()