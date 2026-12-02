#Drive forward untill the encoders say 1m then stop

import time
import motors
import encoders

TARGET= 10398 #ticks for 1m
SPEED = 45 # Using caps for all to show that it is a setting that doesnt change while the code runs
TIME_OUT_MS = 10000 # Give up incase smt is wrong
K = 0.2
MAX_CORRECTION = 10 

encoders.zero()
start = time.ticks_ms()

try: 
    motors.drive(SPEED, SPEED)
    while True:
        left, right = encoders.read()
        average = ((left + right) / 2)
        if average >= TARGET:
            break
        if time.ticks_diff(time.ticks_ms(), start) > TIME_OUT_MS:
            print("Warning, timeout out reached")
            break
        error = left - right 
        correction = K * error
        if correction > MAX_CORRECTION: 
            correction = MAX_CORRECTION
        if correction < -MAX_CORRECTION:
            correction = -MAX_CORRECTION
        left_power = SPEED - correction 
        right_power = SPEED + correction 
        motors.drive(left_power, right_power)
        time.sleep_ms(5)




finally: 
    motors.stop()

time.sleep(0.5)
left, right = encoders.read()
print("1m Done",left, right, "Difference: ", left - right)
