# Pico main program: the Pi sends commands D left right (drive) / S (stop) / Z (zero encoders, time and heading).
# 200 ms watchdog stops the motors if the Pi goes quiet.
# Measures the gyro bias for 10 s at boot (robot must be still), then adds up the heading every loop.
# Sends time,left,right,beam,gx,gy,gz,ax,ay,az,heading to the Pi every 20 ms, only while the Pi is talking.

import sys 
import select 
import time 
import motors
import encoders
import pimoroni_i2c 
import breakout_vl53l5cx
from machine import Pin, I2C
from lsm6dsox_min_claude import LSM6DSOX

#SETUP

#USB input (commands from the Pi)
poll = select.poll() # make a checker that can tell if data is waiting  without stopping
poll.register(sys.stdin, select.POLLIN) # watch the USB inout for data arriving
buffer = "" # collects characters untill a full line has arrived

#Tof
time.sleep(2)  # let the ToF power up fully after a replug before loading its firmware
tof_bus = pimoroni_i2c.PimoroniI2C(sda=6, scl=7, baudrate=1000000) 
sensor = breakout_vl53l5cx.VL53L5CX(tof_bus) 
sensor.set_resolution(breakout_vl53l5cx.RESOLUTION_4X4) 
sensor.set_ranging_frequency_hz(15)
sensor.start_ranging() 
beam = -1 # no distance reading yet, so the CSV never has a blank

#IMU
imu_bus = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000) # 0 is the bus number, 400000 clocks ticks per s ====> the chips "fast mode"
imu = LSM6DSOX(imu_bus, 106)

#Gyro bias
start_time_ms = time.ticks_ms()
total = 0
count = 0

print("Cheking bias, robot MUST remain still for 10s") # Only shows in Micro Pico, the Pi ignores any line that isnt 11 parts long

# Checking bias at every boot as it changes every power up so we measure it each boot
while time.ticks_diff(time.ticks_ms(), start_time_ms) < 10000:
    g, a = imu.read()
    total = total + g[2]
    count = count + 1
    time.sleep_ms(5)
bias = total/count
print(f"Bias: {bias}, Count: {count}")

#Encoders
encoders.zero() 

#Timers for main loop
start = time.ticks_ms() # never changes, it is for the time colum 
last_send = time.ticks_ms() # for the 20 ms timer
last_message = time.ticks_ms() # time of the last good command, used by the watchdog

#Heading timers: set right before the loop so the first dt is ~10 ms, not the 10 s bias wait
heading = 0.0 # heading starts at 0 deg (the way the robot faces at boot)
last_time_us = time.ticks_us() # time of the last IMU reading (µs). each loop's dt = now minus this

#Making the LED come on to show that the set up is finished, the Pico is listening to the Pi
led = Pin(25, Pin.OUT)
led.on()

#Main loop
try:
    while True: 
        #IMU heading: integrate every pass (~90 times a second), not only every 20 ms send, so each dt is small
        # heading = heading + (gz - b) x dt   (θ = θ + (g_z − b) × Δt)
        g, a = imu.read()
        now_us = time.ticks_us()
        dt = time.ticks_diff(now_us, last_time_us)/1000000 # dt gets measured everyloop not assumed.
        last_time_us = now_us 
        heading = heading + (g[2] - bias) * dt # θ = θ + (g_z − b) × Δt, adding up the angle turned since the last loop

        #Tof
        if sensor.data_ready(): 
            distance = sensor.get_data().distance
            beam = min(distance[5], distance[6], distance[9], distance[10]) # the 4 centre zones of the 4x4 grid = a straight-ahead beam, take the closest

        #Reads one character at a time so half a line can never freeze the loop 
        while poll.poll(0): # grab every character that's waiting, not just one
            char = sys.stdin.read(1) # reads one character, never waits for a whole line
            if char == "\n" or char == "\r":
                line = buffer.strip() #full line with the spaces and Enters removed
                buffer = "" # start collecting the next line
                parts = line.split()

                # act on the command: D = drive, S = stop, Z = reset encoders, counts, time and heading
                if len(parts) == 3 and parts[0] == "D":
                    left = float(parts[1])
                    right = float(parts[2])
                    motors.drive(left, right)
                    last_message = time.ticks_ms()
                elif len(parts) == 1 and parts[0] == "S":
                    motors.stop()
                    last_message = time.ticks_ms()
                elif len(parts) == 1 and parts[0] == "Z":
                    encoders.zero()
                    start = time.ticks_ms()
                    last_message = time.ticks_ms()
                    heading = 0.0 # each run starts at 0 same as the encoders

                #anything else that isnt empty is an unknown comand        
                elif line != "":
                    print(f"I dont know that command: {line}")

            #Character wasnnt an ENTER so add it to the line so far
            else: 
                buffer = buffer + char

        #Watchdog
        if time.ticks_diff(time.ticks_ms(), last_message) > 200:
            motors.stop()

        #Send data only while the Pi is talking (stops Linux echoing data back when the port opens)
        # log all 6 raw IMU numbers + heading: record ALL data, a column can't be added after a run    
        if time.ticks_diff(time.ticks_ms(), last_send) >= 20 and time.ticks_diff(time.ticks_ms(), last_message) < 200:
            left_count, right_count = encoders.read()
            time_since_start = time.ticks_diff(time.ticks_ms(), start)
            print(f"{time_since_start},{left_count},{right_count},{beam},{g[0]:.2f},{g[1]:.2f},{g[2]:.2f},{a[0]:.2f},{a[1]:.2f},{a[2]:.2f},{heading:.2f}")
            last_send = time.ticks_ms()

        time.sleep(0.01)

finally:
    motors.stop()
    led.off() # main.py has stopped