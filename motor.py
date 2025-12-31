from machine import Pin, PWM

# Constants and formulas from waveshare code
# double plusesRate = 3.14159265359 * WHEEL_D / ONE_CIRCLE_PLUSES;

# void getLeftSpeed() {
#   unsigned long currentTime = micros();
#   long encoderPulsesA = encoderA.getCount();
#   if (!SET_MOTOR_DIR) {
#     speedGetA = (plusesRate * (encoderPulsesA - lastEncoderA)) / ((double)(currentTime - lastLeftSpdTime) / 1000000);
#     en_odom_l = ((float)encoderPulsesA / ONE_CIRCLE_PLUSES) * WHEEL_D * 3.14159265359;
#   } else {
#     speedGetA = (plusesRate * (lastEncoderA - encoderPulsesA)) / ((double)(currentTime - lastLeftSpdTime) / 1000000);
#     en_odom_l = - ((float)encoderPulsesA / ONE_CIRCLE_PLUSES) * WHEEL_D * 3.14159265359;
#   }
#   lastEncoderA = encoderPulsesA;
#   lastLeftSpdTime = currentTime;
# }

# void rosCtrl(float rosX, float rosZ) {
#   setpointA = rosX - (rosZ * TRACK_WIDTH / 2.0);
#   setpointB = rosX + (rosZ * TRACK_WIDTH / 2.0);
#   setGoalSpeed(setpointA, setpointB);
# }

#   // mainType:02 UGV Rover
#   // #define WHEEL_D 0.0800
#   // #define ONE_CIRCLE_PLUSES  1650(v=0.90) -> 660(v>=0.93)
#   // #define TRACK_WIDTH  0.172
#   // #define SET_MOTOR_DIR false

#   } else if (mainType == 2) {
#     WHEEL_D = 0.0800;
#     ONE_CIRCLE_PLUSES = 660;
#     TRACK_WIDTH = 0.172;
#     SET_MOTOR_DIR = false;

# const uint16_t MAX_PWM = pow(2, ANALOG_WRITE_BITS)-1;
# const uint16_t MIN_PWM = MAX_PWM/4;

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

# int freq = 100000;
# int channel_A = 5;
# int channel_B = 6;

MAX_PWM = 511 #255 # use 1023 (10-bits) for max resolution. For development is better lower speed
MIN_PWM = 0 # Minimum PWM to overcome motor deadzone
PWM_FREQ = 20000  # 20kHz PWM frequency for motor control. Can be used i.e. 50000 for higher freq.


class MotorController:
    def __init__(self, pwm_pin, dir_pin_a, dir_pin_b, freq=PWM_FREQ):
        # Initialize PWM
        self.pwm = PWM(Pin(pwm_pin))
        self.pwm.freq(freq)
        
        # Hardware limits for 8-bit resolution

        
        # Direction pins
        self.dir_a = Pin(dir_pin_a, Pin.OUT)
        self.dir_b = Pin(dir_pin_b, Pin.OUT)
        
        self.stop()

    def set_power(self, power):
        """
        Sets power from -100 to 100.
        Uses 8-bit duty cycle (0-255) with a floor of 63.
        """
        if power == 0:
            self.stop()
            return

        # 1. Set Direction
        if power > 0:
            self.dir_a.value(1)
            self.dir_b.value(0)
        else:
            self.dir_a.value(0)
            self.dir_b.value(1)

        # 2. Scale 0-100% into the range [MIN_PWM to MAX_PWM]
        # Formula: min + (percent/100 * (max - min))
        range_width = MAX_PWM - MIN_PWM
        duty = int(MIN_PWM + (abs(power) / 100 * range_width))

        # 3. Apply 8-bit duty cycle
        self.pwm.duty(duty) 

    def stop(self):
        self.dir_a.value(0)
        self.dir_b.value(0)
        self.pwm.duty(0)