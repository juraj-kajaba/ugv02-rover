import sys
import uselect
import time

# --- SETUP POLLLING FOR STDIN (USB) ---
spoll = uselect.poll()
spoll.register(sys.stdin, uselect.POLLIN)

@micropython.native
def check_serial_commands():
    """
    Drains the serial buffer and updates to the latest command.
    Ensures no lag between RPi5 and ESP32.
    """
    global last_heartbeat
    
    # Process all available lines in the buffer
    while spoll.poll(0): 
        try:
            # Read one line from USB
            line = sys.stdin.readline().strip()
            
            print(f"XXX Received command: {line}")  # Debug print
            # if line.startswith("v:"):
            #     parts = line[2:].split(';')
            #     if len(parts) == 2:
            #         # Update to the freshest setpoints
            #         pid_l.setpoint = float(parts[0])
            #         pid_r.setpoint = float(parts[1])
                    
            #         # Reset safety watchdog
            #         last_heartbeat = time.ticks_ms()
            
            # Important: we only want to drain what is ALREADY there.
            # poll(0) ensures we don't wait for future data.
        except Exception:
            # Skip corrupted lines
            continue 

if __name__ == "__main__":
    # Example usage
    print("Starting serial command check. Type commands:")
    while True:
        check_serial_commands()
        time.sleep(0.05)  # Small delay to prevent CPU hogging