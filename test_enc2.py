from encoder import Encoder
import time

counter_l = Encoder(0, 34, 35)  
counter_r = Encoder(1, 16, 27)   

while True:
    print("Left Encoder Value: ", counter_l.get_position())
    print("Right Encoder Value: ", counter_r.get_position())
    time.sleep(0.5)