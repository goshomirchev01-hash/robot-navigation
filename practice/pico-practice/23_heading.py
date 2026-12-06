#Finds the bias and heading

from machine import I2C
from machine import Pin
import time
from lsm6dsox_min_claude import LSM6DSOX

#bus set up
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000) # 0 is the bus number, 400000 clocks ticks per s ====> the chips "fast mode"

print(i2c.scan())

imu = LSM6DSOX(i2c, 106) # sets the IMU up: 208 readings/s, gyro range ±1000 deg/s, accel ±4 g
print("Keep robot still")
total = 0
count = 0
start_time_ms = time.ticks_ms()

#Average up to 2000 still readings so we can get the bias (10k/5)
while time.ticks_diff(time.ticks_ms(), start_time_ms) < 10000:
    g, a = imu.read()
    total = total + g[2]
    count = count + 1
    time.sleep_ms(5)

bias = total/count
print(f"Bias: {bias}, Count: {count}")
#bias = 0 # TEST ONLY: see the drift with no bias correction

#Times need to be after the bias 10s loop, if not then the first dt would come out as 10s and mess with the heading ====> (g_z-b)*10
last_time_us = time.ticks_us() # us means it uses mircrosecs instead of ms, the loops is about 10ms and time.ticks_ms is good to about +/- 1 (10% error)
last_print_ms = time.ticks_ms()
heading = 0.0

while True:
    g, a = imu.read()
    now_us = time.ticks_us()
    dt = time.ticks_diff(now_us, last_time_us) / 1000000 # dt gets measured each loop, not assumed 
    last_time_us = now_us
    heading = heading + (g[2] - bias) * dt # θ = θ + (g_z − b) × Δt, adding up the angle turned since the last loop

    if time.ticks_diff(time.ticks_ms(), last_print_ms) >= 200: # has it been longer than 200ms since last print
        print(f"Heading: {heading:.1f}") # print to 1 decimal point
        last_print_ms = time.ticks_ms() # reset time

    time.sleep_ms(10) # same 10ms loop as main.py so it matches 




