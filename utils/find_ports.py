import serial.tools.list_ports

def scan_ports():
    # Get a list of all available serial ports
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("No USB devices found! Check the connection and power.")
        return

    print(f"{'Port':<20} | {'Description':<30} | {'HWID'}")
    print("-" * 70)
    
    for port in ports:
        print(f"{port.device:<20} | {port.description:<30} | {port.hwid}")

if __name__ == "__main__":
    scan_ports()