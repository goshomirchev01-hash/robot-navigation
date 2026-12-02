#Drive forward untill the encoders say 1m then stop

#IMPORTS
import time
import motors # my tollbox: motor control with stop()
import encoders # my toolbox: read() and zero() for the ticks
import pimoroni_i2c # pimoroni I2C bus, the one the tof talks on
import breakout_vl53l5cx # pimoroni driver fot the tof
import os # lists the files on the pico(MicroPico toolbox)

#FILE NAME:pick the next free runN.csv
run_number = 1
while f"run{run_number}.csv" in os.listdir(): # builds the name eg run1.csv, the f feels in the number, os.listdir lists all files 
    run_number = run_number + 1
file_name = f"run{run_number}.csv"
print("Saving file as", file_name)

#Settings in all caps
TARGET= 10398 #ticks for 1m
SPEED = 45 # power in % max is 65% due to the 9V supply
TIME_OUT_MS = 10000 # Give up incase smt is wrong
K = 2
MAX_CORRECTION = 10 
STOP_DISTANCE_MM = 150
STALL_MS = 300

#VL53L5CX tof Setup, sensor above encoders as it takes a few sec and dont want that counting in the TIME_OUT_MS
i2c = pimoroni_i2c.PimoroniI2C(sda=6, scl=7, baudrate=1000000) #baudrate is the speed of the bus, 1Mhz is the max for the VL53L5CX, 400kHz is the default for the Pico
print("Starting VL53L5CX........")
sensor = breakout_vl53l5cx.VL53L5CX(i2c) # waking the sensor up, takes a few seconds(sensing the firmware file as the sensor has no build in memory)
sensor.set_resolution(breakout_vl53l5cx.RESOLUTION_4X4) # max grids we can have is 8x8
sensor.set_ranging_frequency_hz(15)
sensor.start_ranging()#starts measurint from now on 
print("Sensor Running") 

#Encoder Setup 
encoders.zero()
start = time.ticks_ms() #microPython tool for measuring time 
left_last = 0 #encoder ticks at start (using them for stall detection)
right_last = 0
left_moved_ms = start # when each wheel last moved
right_moved_ms = start
log = []
beam = -1 # used -1 instead of 0 to show that theres no reading yet 

try: 
    motors.drive(SPEED, SPEED)
    while True:
        #Reached 1m ?
        left, right = encoders.read()
        average = ((left + right) / 2)
        if average >= TARGET:
            print("1m Done")
            break
        #Time out check
        if time.ticks_diff(time.ticks_ms(), start) > TIME_OUT_MS:
            print("Warning, timeout out reached")
            break

        #STALL DETECTION LEFT WHEEL
        now = time.ticks_ms()
        if left != left_last: #count changed, so its moving 
            left_last = left  # remember new count
            left_moved_ms = now # re,ember when it moved
        if time.ticks_diff(now, left_moved_ms) > STALL_MS:
            print("Left wheel stalled")
            break

        #STALL DETECTION RIGHT WHEEL
        if right != right_last:
            right_last = right
            right_moved_ms = now
        if time.ticks_diff(now, right_moved_ms) > STALL_MS:
            print("Right wheel stalled")
            break

        #P control
        error = left - right 
        correction = K * error
        if correction > MAX_CORRECTION: 
            correction = MAX_CORRECTION # CAP
        if correction < -MAX_CORRECTION:
            correction = -MAX_CORRECTION # CAP when reversing
        left_power = SPEED - correction 
        right_power = SPEED + correction 
        motors.drive(left_power, right_power)

        #Log from now on: time sice start, counts and power
        now_ms = time.ticks_diff(time.ticks_ms(), start) # start counting time from now and compare to TIME_OUT_MS
        log.append((now_ms, left, right, left_power, right_power, beam)) # remember 2 sets of brackets, one for append() and one for the tuples

        #Obstacle detection
        if sensor.data_ready():
            distance = sensor.get_data().distance
            beam = min(distance[5], distance[6], distance[9], distance[10])
            if beam < STOP_DISTANCE_MM:
                print(f"Warning: Object Detected at {beam}mm")
                break
        time.sleep_ms(5) #200 loops a sec

finally: 
    motors.stop() # always stop the motors no matter what

#Results
time.sleep(0.5)
left, right = encoders.read()
print(f"Final encoder reading: |Left: {left} |Right: {right} |Difference: {left - right}|")

#Save the CSV
with open(file_name, "w") as file: #Opens a file with the number above
    file.write("time_ms,left,right,left_power,right_power,beam\n") # writes the files 
    for t, l, r, lp, rp, d in log: # the things being recorder
        file.write(f"{t},{l},{r},{lp},{rp},{d}\n")
    
print("File saved as:", file_name)

