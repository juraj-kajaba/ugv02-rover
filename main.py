
import time
import uasyncio as asyncio
from machine import I2C, Pin
from display import DisplayManager
from power_manager import PowerManager
from motor import MotorController
from encoder import Encoder
from pid import PIDController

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

#define AENCA 35        // Encoder A input      
#define AENCB 34

#define BENCB 16        // Encoder B input     
#define BENCA 27

# --- MOTOR CONFIGURATION ---
LEFT_MOTOR_PWM = 25
LEFT_MOTOR_DIR_A = 21
LEFT_MOTOR_DIR_B = 17

RIGHT_MOTOR_PWM = 26
RIGHT_MOTOR_DIR_A = 22
RIGHT_MOTOR_DIR_B = 23

# --- ENCODER CONFIGURATION ---
LEFT_ENCODER_A = 35
LEFT_ENCODER_B = 34
RIGHT_ENCODER_A = 27
RIGHT_ENCODER_B = 16

# --- PID CONFIGURATION ---
KP = 25.0           # Proportional gain
KI = 90.0         # Integral gain
KD = 0            # Derivative gain
WINDUP_LIMITS = 100 # Integral windup limits (100% of max PWM)


# --- INITIALIZATION ---
# Create the SHARED I2C instance using constants
i2c = I2C(I2C_ID, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN), freq=SCL_FREQ)

pm = PowerManager(i2c)    

display = DisplayManager(i2c, oled_addr=0x3c, power_manager=pm)

# Initialize the motor instance
motor_left = MotorController(LEFT_MOTOR_PWM, LEFT_MOTOR_DIR_A, LEFT_MOTOR_DIR_B)
motor_right = MotorController(RIGHT_MOTOR_PWM, RIGHT_MOTOR_DIR_A, RIGHT_MOTOR_DIR_B)
enc_left = Encoder(LEFT_ENCODER_A, LEFT_ENCODER_B)
enc_right = Encoder(RIGHT_ENCODER_A, RIGHT_ENCODER_B)

pidLeft = PIDController(kp=KP, ki=KI, kd=KD, max_out=WINDUP_LIMITS)
pidRight = PIDController(kp=KP, ki=KI, kd=KD, max_out=WINDUP_LIMITS)

pidLeft.setpoint = 0.8  # Target speed in m/s
pidRight.setpoint = 0.8 # Target speed in m/s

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


async def motor_control_loop(id, motor, encoder, pid, loop_freq=50):
    """Main speed regulation loop running at 50Hz"""
    print("PID controller active.")
    last_time = time.ticks_us()

    # Calculate interval in milliseconds
    interval_ms = int(1000 / loop_freq)

    counterRun = 0 # counter the number of loops for debug output
    a  = ""  # string to accumulate debug info

    while True:
        # 1. Delta time calculation
        now = time.ticks_us()
        dt = time.ticks_diff(now, last_time) / 1_000_000.0
        last_time = now
        
        if dt <= 0:
            await asyncio.sleep_ms(interval_ms)
            continue
            
        # 2. Get current speed in m/s
        actual_speed = encoder.get_speed()  
        actual_pos = encoder.get_position()
        
        # 3. Calculate PID output
        pwm_target = pid.calculate(actual_speed, dt)
        
        # 4. Apply to hardware
        motor.set_power(pwm_target)

        # Debug output every second
        if counterRun % 50 == 0: # every second
            print(f"{id} - | Target Speed: {pid.setpoint:.3f} m/s | Actual Speed: {actual_speed:.3f} m/s | PWM: {pwm_target:.1f}")
        counterRun += 1

        # if counterRun < 100:
        #     a = a + f"{dt} | {id} | Target Speed: {pid.setpoint:.3f} m/s | Actual Speed: {actual_speed:.3f} m/s | Actual Position: {actual_pos} | PWM: {pwm_target:.1f}\n"
        # elif counterRun == 100:
        #     print(a)
        #     motor.set_power(0)
        #     # break

        await asyncio.sleep_ms(interval_ms) # 50Hz interval


async def motor_test_task():
    """Asynchronous task to control a single motor in a loop."""
    while True:
        print("Motor: Moving Forward at 50% power")
        motor_left.set_power(50)
        motor_right.set_power(50)        
        await asyncio.sleep(3) # Let it run for 3 seconds

        print("Left Encoder Position:", enc_left.get_position())
        print("Right Encoder Position:", enc_right.get_position())
        enc_left.reset()
        enc_right.reset()
        
        print("Motor: Stopping")
        motor_left.stop()
        motor_right.stop()                
        await asyncio.sleep(2) # Stay stopped for 2 seconds
        
        print("Motor: Moving Backward at 75% power")
        motor_left.set_power(-75)
        motor_right.set_power(-75)
        await asyncio.sleep(3) # Let it run for 3 seconds

        print("Left Encoder Position:", enc_left.get_position())
        print("Right Encoder Position:", enc_right.get_position())
        enc_left.reset()
        enc_right.reset()


        print("Motor: Moving Forward at 100% power")
        motor_left.set_power(100)
        motor_right.set_power(100)
        await asyncio.sleep(3) # Let it run for 3 seconds

        print("Left Encoder Position:", enc_left.get_position())
        print("Right Encoder Position:", enc_right.get_position())
        enc_left.reset()
        enc_right.reset()


        print("Motor: Moving Backward at 100% power")
        motor_left.set_power(-100)
        motor_right.set_power(-100)
        await asyncio.sleep(3) # Let it run for 3 seconds

        print("Left Encoder Position:", enc_left.get_position())
        print("Right Encoder Position:", enc_right.get_position())        
        enc_left.reset()
        enc_right.reset()

        print("Motor: Stopping")
        motor_left.stop()
        motor_right.stop()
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
        motor_right.stop()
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
    motor_right.stop()
    print("Safety check: Motors stopped.")

    try:
        print("Initializing UGV02 Async Engine...")
        
        # Run all tasks simultaneously using gather
        await asyncio.gather(
            update_display_task(),
            monitor_power_task(),
            # motor_control_loop("Left", motor_left, enc_left, pidLeft, loop_freq=50),
            motor_control_loop("Right", motor_right, enc_right, pidRight, loop_freq=50)
            # motor_test_task()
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
