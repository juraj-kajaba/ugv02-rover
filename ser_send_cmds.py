import serial
import time

# --- CONFIGURATION ---
# On RPi 5, /dev/ttyAMA0 is the default hardware UART on pins 14/15
SERIAL_PORT = '/dev/ttyProg' 
BAUD_RATE = 115200

def main():
    try:
        # Initialize Serial Port (Send Only)
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE)
        print(f"Connection established on {SERIAL_PORT}")
        print("Format: 'left_speed right_speed' (e.g., 0.4 -0.4)")
        
        while True:
            # Get user input from console
            user_input = input("Target > ").strip().lower()
            
            if user_input in ['exit', 'quit']:
                break
            
            try:
                # Parse the input
                speeds = user_input.split()
                if len(speeds) == 2:
                    l_spd = float(speeds[0])
                    r_spd = float(speeds[1])
                    
                    # Construct and send the protocol string
                    # Format must match ESP32 Commander: "v:left;right\n"
                    command = f"v:{l_spd:.2f};{r_spd:.2f}\n"
                    ser.write(command.encode('utf-8'))
                    
                elif user_input == 'stop' or user_input == 's':
                    ser.write(b"v:0.00;0.00\n")
                    print("Stop command sent.")
                    
            except ValueError:
                print("Invalid input. Please enter two numbers.")

    except serial.SerialException as e:
        print(f"Serial Error: {e}")
    except KeyboardInterrupt:
        print("\nScript terminated by user.")
    finally:
        # Final safety stop and cleanup
        if 'ser' in locals() and ser.is_open:
            ser.write(b"v:0.00;0.00\n")
            ser.close()
            print("Serial port closed.")

if __name__ == "__main__":
    main()