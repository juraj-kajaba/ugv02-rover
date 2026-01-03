import time
from machine import RTC

# Inicializácia RTC (Real Time Clock)
rtc = RTC()

# Ak chceš nastaviť čas manuálne (rok, mesiac, deň, deň_v_týždni, hod, min, sek, subsek)
# rtc.datetime((2025, 1, 2, 4, 7, 0, 0, 0)) 

def print_time_loop():
    print("Spúšťam výpis času (Ukončíš cez Ctrl+C)...")
    
    while True:
        # Získanie aktuálneho času z RTC
        t = rtc.datetime()
        
        # Formátovanie výstupu: RRRR-MM-DD HH:MM:SS
        # Používame f-string pre čistý kód (dostupné v novšom MicroPythone)
        timestamp = "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
            t[0], t[1], t[2], t[4], t[5], t[6]
        )
        
        # Výpis do sériovej linky (uvidíš v mpremote alebo v skripte na RPi5)
        print(f"XDEBUG_TIME: {timestamp}")
        
        # Pauza 1 sekunda
        time.sleep(1)

# Spustenie funkcie
if __name__ == "__main__":
    try:
        print_time_loop()
    except KeyboardInterrupt:
        print("\nSlučka zastavená.")