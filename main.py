
import time
import uasyncio as asyncio
from machine import I2C, Pin
from display import DisplayManager
from power_manager import PowerManager
from motor import MotorController

# --- CONFIGURATION CONSTANTS ---
I2C_ID = 0
SCL_PIN = 33
SDA_PIN = 32
SCL_FREQ = 400000   
DISPLAY_REFRESH = 1  # refresh display every 1 second


#define PWMA 25         // Motor A PWM control  
#define AIN2 17         // Motor A input 2     
#define AIN1 21         // Motor A input 1     
#define BIN1 22         // Motor B input 1       
#define BIN2 23         // Motor B input 2       
#define PWMB 26         // Motor B PWM control  
# --- MOTOR CONFIGURATION ---
LEFT_MOTOR_PWM = 25
LEFT_MOTOR_DIR_A = 21
LEFT_MOTOR_DIR_B = 17

RIGHT_MOTOR_PWM = 26
RIGHT_MOTOR_DIR_A = 22
RIGHT_MOTOR_DIR_B = 23

# --- INITIALIZATION ---
# Create the SHARED I2C instance using constants
i2c = I2C(I2C_ID, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN), freq=SCL_FREQ)

pm = PowerManager(i2c)    

display = DisplayManager(i2c, oled_addr=0x3c, power_manager=pm)

# Initialize the motor instance
motor_left = MotorController(LEFT_MOTOR_PWM, LEFT_MOTOR_DIR_A, LEFT_MOTOR_DIR_B)

# --- ASYNC TASKS ---
async def update_display_task():
    """Updates the OLED screen at a fixed interval of 1 second."""
    while True:
        # Update line content before drawing
        display.line1 = "MODE: ASYNC"
        display.line2 = f"UPTIME: {time.ticks_ms() // 1000}s"
        display.line3 = "SYSTEM: ONLINE"
        
        # Trigger the physical draw to OLED
        display.oledUpdate()
        
        # Yield control to the scheduler for 1000ms
        await asyncio.sleep(DISPLAY_REFRESH)


async def monitor_power_task():
    """Continuously monitors battery health in the background."""
    while True:        
        if pm.is_critical:
            # Low battery threshold for 3S Li-ion
            print(f"CRITICAL WARNING: Low Battery at {pm.bus_voltage:.2f}V")
        
        # Power monitoring happens every 500ms
        await asyncio.sleep(0.5)


async def motor_test_task():
    """Asynchronous task to control a single motor in a loop."""
    while True:
        print("Motor: Moving Forward at 50% power")
        motor_left.set_power(50)
        await asyncio.sleep(3) # Let it run for 3 seconds
        
        print("Motor: Stopping")
        motor_left.stop()
        await asyncio.sleep(2) # Stay stopped for 2 seconds
        
        print("Motor: Moving Backward at 75% power")
        motor_left.set_power(-75)
        await asyncio.sleep(3) # Let it run for 3 seconds

        print("Motor: Moving Forward at 100% power")
        motor_left.set_power(100)
        await asyncio.sleep(3) # Let it run for 3 seconds

        print("Motor: Stopping")
        motor_left.stop()
        await asyncio.sleep(2)


def clean_exit(reason="User Interrupt"):
    """
    Synchronous function to safely shut down hardware.
    Called from 'finally' to ensure execution.
    """
    print(f"\n[CLEAN EXIT] Reason: {reason}")
    
    # 1. Stop all physical movement immediately
    try:
        motor_left.stop()
    except:
        pass # Prevent secondary errors during shutdown


    # 2. Clear the display
    try:
        display.oled.fill(0)
        display.oled.show()
    except:
        print("Could not update OLED during exit.")



# --- MAIN ENTRY POINT ---

async def main():
    """The main coordinator that runs all tasks concurrently."""

# --- SAFETY FIRST ---
    # In case the previous run crashed, stop motors immediately
    motor_left.stop() 
    print("Safety check: Motors stopped.")

    try:
        print("Initializing UGV02 Async Engine...")
        
        # Run all tasks simultaneously using gather
        await asyncio.gather(
            update_display_task(),
            monitor_power_task(),
            motor_test_task()
        )
    except asyncio.CancelledError:
            # This is triggered when the loop is being stopped
            print("Tasks cancelled")     
         
if __name__ == "__main__":
    try:
        # Entry point for the uasyncio event loop
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Process interrupted by user.")
    finally:
        # This will ALWAYS run
        clean_exit("Shutdown")
