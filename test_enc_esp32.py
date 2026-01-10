from machine import Pin, Encoder
import time

counter_l = Encoder(0, Pin(34, Pin.IN), Pin(35, Pin.IN), phases=2)   # create Encoder for pins 0, 1 and begin counting
counter_r = Encoder(1, Pin(16, Pin.IN), Pin(27, Pin.IN), phases=2)   # create Encoder for pins 0, 1 and begin counting

while True:
    print("Left Encoder Value: ", counter_l.value())
    print("Right Encoder Value: ", counter_r.value())
    time.sleep(0.5)