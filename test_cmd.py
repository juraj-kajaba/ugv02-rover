import time
from commander import Commander

def main():
    # 1. Initialize the Commander
    cmd = Commander()
    
    # Track the last known speeds to only print on change
    last_l = 0.0
    last_r = 0.0

    print("--- ESP32 Serial Communication Test ---")
    print("Waiting for commands in format: v:left;right")
    print("Example: v:0.85;-0.50")
    print("---------------------------------------")

    try:
        while True:
            # 2. Regularly poll the serial buffer
            cmd.update()
            
            # 3. Check getters for changes
            current_l = cmd.left_target_speed
            current_r = cmd.right_target_speed
            
            # 4. If targets changed, report it immediately
            if current_l != last_l or current_r != last_r:
                print("\n[NEW COMMAND RECEIVED]")
                print(f"  Target Left:  {current_l}")
                print(f"  Target Right: {current_r}")
                print(f"  Status: State Updated Successfully")
                
                # Update tracking variables
                last_l = current_l
                last_r = current_r

            # Small delay to prevent the loop from saturating the CPU
            # during this simple test (simulating a 100Hz frequency)
            time.sleep_ms(10)

    except KeyboardInterrupt:
        print("\nTest stopped by user.")

if __name__ == "__main__":
    main()