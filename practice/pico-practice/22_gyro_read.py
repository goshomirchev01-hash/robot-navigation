#print the IMU's 6 readings to find the vertical axis and the sign of a left turn 

from machine import I2C
from machine import Pin
import time
from lsm6dsox_min_claude import LSM6DSOX

#bus set up
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000) # 0 is the bus number, 400000 clocks ticks per s ====> the chips "fast mode"

print(i2c.scan())

imu = LSM6DSOX(i2c, 106) # sets the IMU up: 208 readings/s, gyro range ±1000 deg/s, accel ±4 g

while True:
    g, a = imu.read() # g = gyro, a = aceel
    print(f"gx:{g[0]:.2f}, gy:{g[1]:.2f}, gz:{g[2]:.2f}, ax:{a[0]:.2f}, ay:{a[1]:.2f}, az:{a[2]:.2f}") # 2 deciamls so screen stays readible 
    time.sleep(0.2)
    


