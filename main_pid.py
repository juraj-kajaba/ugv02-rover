import time
from machine import I2C, Pin
from motor_controller import MotorController
from commander import Commander
from power_manager import PowerManager
from display import DisplayManager

# --- SYSTEM SETTINGS ---
LOOP_FREQUENCY_HZ = 100
TELEMETRY_INTERVAL_MS = 1000  # Frequency for terminal/display updates
POWER_CHECK_INTERVAL_MS = 500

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

    # Timing variables for the high-priority PID loop
    period_us = 1_000_000 // LOOP_FREQUENCY_HZ
    last_run_us = time.ticks_us()
    next_run_us = last_run_us + period_us
    
    # Timers for low-priority background tasks
    last_telemetry_ms = 0
    last_power_ms = 0

    print("UGV02 Executive Loop Started at {}Hz".format(LOOP_FREQUENCY_HZ))
    print("Awaiting serial commands in format 'v:left;right'")

    try:
        while True:
            current_us = time.ticks_us()
            
            # --- HIGH PRIORITY: CONTROL & COMMUNICATION ---
            if time.ticks_diff(current_us, next_run_us) >= 0:
                # Calculate precise dt (delta time)
                dt = time.ticks_diff(current_us, last_run_us) / 1_000_000.0
                last_run_us = current_us
                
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

            # Telemetry and UI Update
            if time.ticks_diff(current_ms, last_telemetry_ms) > TELEMETRY_INTERVAL_MS:
                # Update OLED
                display_mgr.line1 = "MODE: CMD_LISTEN"
                display_mgr.line2 = "L:{:.2f} R:{:.2f}".format(left_motor.current_speed, right_motor.current_speed)
                display_mgr.line3 = "BATT: {:.2f}V".format(power_mgr.bus_voltage)
                display_mgr.oledUpdate()
                
                # Send telemetry to Raspberry Pi via Serial
                print("TELE: L_SPD={:.2f}, R_SPD={:.2f}, VBAT={:.2f}"
                      .format(left_motor.current_speed, right_motor.current_speed, power_mgr.bus_voltage))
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