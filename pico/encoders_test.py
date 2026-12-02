# count left wheel ticks while the motor runs 

import time
import motors
import encoders

encoders.zero()
try:
    motors.drive(45, 45)
    for _ in range(8):
        time.sleep(0.25)
        left, right = encoders.read()
        print(left, right)

finally:
    motors.stop()


