import time
from machine import Pin

from encoder import Encoder 

# Inicializácia (použi svoje reálne piny)
# pin_a=26, pin_b=27 sú bežné pre UGV02
enc = Encoder(pin_a=27, pin_b=16)

def run_test():
    print("--- TEST ENKODÉRA SPUSTENÝ ---")
    print("1. Poznač si polohu ventilu alebo si urob značku na koleso.")
    print("2. Otoč kolesom rukou presne o jednu otáčku (360 stupňov).")
    print("3. Sleduj hodnotu v konzole.")
    print("-" * 30)
    
    enc.reset()
    
    try:
        while True:
            current_pos = enc.get_position()
            print(f"Aktuálny počet pulzov: {current_pos}", end='\r')
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nTest ukončený užívateľom.")

if __name__ == "__main__":
    run_test()