# Pico main program: the Pi sends D left right / S commands.
# 200 ms watchdog stops the motors if the Pi goes quiet.
# Sends time,left,right,beam to the Pi every 20 ms.

import sys 
import select 
import time 
import motors
import encoders
import pimoroni_i2c 
import breakout_vl53l5cx
from machine import Pin

#Setup
#USB input (commands from the Pi)
poll = select.poll() # make a checker that can tell if data is waiting  without stopping
poll.register(sys.stdin, select.POLLIN) # watch the USB inout for data arriving
buffer = "" # collects characters untill a full line has arrived

#Tof
time.sleep(2)  # let the ToF power up fully after a replug before loading its firmware
i2c = pimoroni_i2c.PimoroniI2C(sda=6, scl=7, baudrate=1000000) 
sensor = breakout_vl53l5cx.VL53L5CX(i2c) 
sensor.set_resolution(breakout_vl53l5cx.RESOLUTION_4X4) 
sensor.set_ranging_frequency_hz(15)
sensor.start_ranging() 
beam = -1 # no distance reading yet, so the CSV never has a blank

#Encoders
encoders.zero() 

#Timers
start = time.ticks_ms() # never changes, it is for the time colum 
last_send = time.ticks_ms() # for the 20 ms timer
last_message = time.ticks_ms() # time of the last good command, used by the watchdog

#Making the LED come on to show that the set up is finished, the Pico is listening to the Pi
led = Pin(25, Pin.OUT)
led.on()

#Main loop
try:
    while True: 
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

                # act on the command: D = drive, S = stop, Z = reset encoders, counts and times = 0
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

                #anything that isnt empty is a command idk         
                elif line != "":
                    print(f"I dont know that command: {line}")

            #char wasnt an enter so add it to the line so far
            else: 
                buffer = buffer + char

        #Watchdog
        if time.ticks_diff(time.ticks_ms(), last_message) > 200:
            motors.stop()

        #send data only while the Pi is talking (the second check < 200), (stops linux echoing data when the port opens)       
        if time.ticks_diff(time.ticks_ms(), last_send) >= 20 and time.ticks_diff(time.ticks_ms(), last_message) < 200:
            left_count, right_count = encoders.read()
            time_since_start = time.ticks_diff(time.ticks_ms(), start)
            print(f"{time_since_start},{left_count},{right_count},{beam}")
            last_send = time.ticks_ms()

        time.sleep(0.01)

finally:
    motors.stop()
    led.off() # main.py has stopped