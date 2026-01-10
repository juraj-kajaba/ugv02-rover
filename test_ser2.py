import serial
import time

# Configuration - Ensure this matches your ESP32 baudrate
SERIAL_PORT = '/dev/ttyProg' 
BAUD_RATE = 115200

def run_communication():
    try:
        # Initialize Serial with a short timeout for non-blocking reads
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.05)
        print(f"Connected to {SERIAL_PORT}. Receiving logs...")
        
        # Wait for ESP32 to reboot after connection
        time.sleep(2)

        while True:
            # --- 1. SEND COMMAND TO ESP32 ---
            # Sending 0.5 m/s speed to both motors
            command = "v:0.5;0.6\n"
            ser.write(command.encode('utf-8'))
            
            # --- 2. RECEIVE MESSAGES FROM ESP32 ---
            # Check if there is data waiting in the RX buffer
            while ser.in_waiting > 0:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    if line:
                        print(f"[ESP32 LOG]: {line}")
                except UnicodeDecodeError:
                    # Ignore corrupted bytes during startup
                    pass

            # Maintain a 20Hz loop (50ms delay)
            time.sleep(0.05)

    except serial.SerialException as e:
        print(f"Serial Error: {e}")
    except KeyboardInterrupt:
        # Emergency Stop on Exit
        ser.write("v:0.0;0.0\n".encode('utf-8'))
        ser.close()
        print("\nCommunication stopped. Motors zeroed.")

if __name__ == "__main__":
    run_communication()