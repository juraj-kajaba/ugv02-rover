"""Main Executive Loop for UGV02 with PID Control.
Handles initialization, high-priority PID control loop, and low-priority monitoring tasks."""

import time
from machine import I2C, Pin
from motor_controller import MotorController
from commander import Commander
from power_manager import PowerManager
from display import DisplayManager

# --- SYSTEM SETTINGS ---
LOOP_FREQUENCY_HZ = 100
TELEMETRY_INTERVAL_MS = 1000  # Frequency for terminal/display updates
OLED_INTERVAL_MS = 10000  # Frequency for terminal/display updates
POWER_CHECK_INTERVAL_MS = 500

# Minimum threshold: 7ms (70% of our 10ms target)
# This ensures we always have a healthy amount of encoder ticks to process.
MIN_DT_S = 0.007

def main():
    # 1. Initialize Shared Communication & Hardware Management
    i2c = I2C(0, scl=Pin(33), sda=Pin(32), freq=400000)
    power_mgr = PowerManager(i2c)
    display_mgr = DisplayManager(i2c, oled_addr=0x3c, power_manager=power_mgr)
    
    # 2. Initialize Commander (The Source of Truth for targets)
    cmd = Commander()
    
    # 3. Initialize Self-Configuring Motor Controllers
    # The commander is injected into both to provide target speeds via getters
    left_motor = MotorController(side="left", commander=cmd)
    right_motor = MotorController(side="right", commander=cmd)


    # 4. For testing: Set initial speeds and disable PID
    left_motor.pid_enabled = True
    right_motor.pid_enabled = True
    # left_motor.set_manual_pwm(0.0)
    # right_motor.set_manual_pwm(0.0

    # Timing variables for the high-priority PID loop
    period_us = 1_000_000 // LOOP_FREQUENCY_HZ
    last_run_us = time.ticks_us()
    next_run_us = last_run_us + period_us
    dt = 0.0
    
    # Timers for low-priority background tasks
    last_telemetry_ms = 0 
    last_oled_ms = 0
    last_power_ms = 0

    print("UGV02 Executive Loop Started at {}Hz".format(LOOP_FREQUENCY_HZ))
    print("Awaiting serial commands in format 'v:left;right'")

    try:
        while True:
            current_us = time.ticks_us()
            
            # --- HIGH PRIORITY: CONTROL & COMMUNICATION ---
            if time.ticks_diff(current_us, next_run_us) >= 0:

                # Calculate raw time since the LAST SUCCESSFUL execution
                raw_dt = time.ticks_diff(current_us, last_run_us) / 1_000_000.0

                # PROTECTION: If dt is too small, skip this PID step.
                # This prevents "0 tick" samples and PID division-by-zero errors.
                if raw_dt < MIN_DT_S:
                    # We move next_run_us forward so the scheduler stays on track,
                    # but we DO NOT update last_run_us. This causes dt to grow 
                    # for the next iteration.
                    next_run_us = time.ticks_add(next_run_us, period_us)
                    continue

                # --- VALID CYCLE STARTS HERE ---
                last_run_us = current_us
                dt = raw_dt
                
                # A. Update Commander (Check Serial Buffer)
                cmd.update()
                
                # B. Update Motors (Fetch new targets and execute PID)
                left_motor.update_state(dt)
                right_motor.update_state(dt)
                
                # Schedule next iteration deadline
                next_run_us = time.ticks_add(next_run_us, period_us)

            # --- LOW PRIORITY: MONITORING ---
            current_ms = time.ticks_ms()

            # Battery Safety Check
            if time.ticks_diff(current_ms, last_power_ms) > POWER_CHECK_INTERVAL_MS:
                if power_mgr.is_critical:
                    print("[CRITICAL] Low Battery: {:.2f}V".format(power_mgr.bus_voltage))
                last_power_ms = current_ms


            if time.ticks_diff(current_ms, last_oled_ms) > OLED_INTERVAL_MS:
                # Update OLED
                display_mgr.line1 = "MODE: CMD_LISTEN"
                display_mgr.line2 = "L:{:.2f} R:{:.2f}".format(left_motor.current_speed, right_motor.current_speed)
                display_mgr.line3 = "BATT: {:.2f}V".format(power_mgr.bus_voltage)
                display_mgr.oledUpdate()

                last_oled_ms = current_ms


            # Telemetry and UI Update
            if time.ticks_diff(current_ms, last_telemetry_ms) > TELEMETRY_INTERVAL_MS:
                
                # Get references to PID objects for the print
                lp = left_motor.pid
                rp = right_motor.pid

                # Structured Telemetry: Machine-readable and Human-readable
                # We include dt to monitor loop health and P/I/D to monitor control health
                print("TELE: L_TGT={:.2f}, R_TGT={:.2f}, L_SPD={:.2f}, R_SPD={:.2f}, VBAT={:.2f}, l_pwm={:.1f}, r_pwm={:.1f}"
                    .format(left_motor.target_speed, 
                            right_motor.target_speed,
                            left_motor.current_speed, 
                            right_motor.current_speed, 
                            power_mgr.bus_voltage, 
                            left_motor.current_pwm,
                            right_motor.current_pwm))
                last_telemetry_ms = current_ms

            # Short yield to prevent CPU starvation
            time.sleep_us(50)

    except KeyboardInterrupt:
        print("\n[STOP] User interrupt received.")
    finally:
        # Emergency Shutdown: Stop all PWM and reset hardware state
        left_motor.stop()
        right_motor.stop()
        print("[STOP] Motors halted. System safe.")

if __name__ == "__main__":
    main()