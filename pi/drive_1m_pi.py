# Pi program: drives the robot 1 m straight by sending D left right to the Pico.
# P-control on the encoder count difference keeps it straight (KP designed from the step-test model)
# Logs every Pico line plus the powers and IMU sent to data/stage_2/runN.csv
# Stops at 1 m, on timeout or on Ctrl+C and always sends S at the end then logs 0.5s more with S

import serial
import time 
import os
import math

#Settings
TARGET = 10400
SPEED = 45
KP = 0.05
MAX_CORRECTION = 10
TIME_OUT_S = 10 # s because the pi uses time.time() instead of time.ticks_ms()
MM_PER_COUNT = 0.0962 # distance covered by wheel in 1 encoder count
TRACK_MM = 174 # track width

#File name
FOLDER = "/home/georgi/robot-navigation/data/stage_2"
run_number = 1
while f"run{run_number}.csv" in os.listdir(FOLDER):
    run_number = run_number + 1
path = f"{FOLDER}/run{run_number}.csv"
print(f"Saving to: {path}")

#Open the port and zero the Pico
port = serial.Serial("/dev/ttyACM0", 115200, timeout=1) # timeout=1 so readline gives up after 1s instead of waiting forever
#first Z after boot was lost in run24 (time started at 41651, heading not zeroed)
port.write("\n".encode()) #finishes off any half line the port-opening echo left in the Pico's buffer
time.sleep(0.2) # let the port settle before the command that matters
port.reset_input_buffer() # throws away any bytes already waiting in the Pi's receive buffer, leftover lines from the previous run made every 2nd run think 1 m was already done
port.write("Z\n".encode())
start = time.time()

log = [] # every log is kept here and saved to the csv
left_power = 0 # the first values to wake the Pico up
right_power = 0
stopping = False # After the 1m, keep logging ~0.5s so the csv ends with the robot fully stopped (thats when measuring by tape so its more accurate)
stop_time = 0
#Tracking variables
x_encoders =  0
y_encoders = 0
x_gyro = 0
y_gyro = 0
heading_encoders = 0
last_left = 0
last_right = 0

#Main loop
try: 
    while True:
        #Timeout
        elapsed = time.time() - start #time since start
        if elapsed > TIME_OUT_S:
            print("Warning: Time out reached")
            break
        #Send every loop even after a bad line so the Pico never goes quiet
        if stopping == True:
            port.write("S\n".encode()) # Keep motors off while finishing logging
        else:
            port.write(f"D {left_power} {right_power}\n".encode())
        #Read one line 
        line = port.readline().decode().strip()
    
        #Split it 
        parts = line.split(",")
        if len(parts) != 11: # Skip anything that isnt 11 values
            continue
       
        #Turn the text into numbers
        try: # using try here so that only clean lines reach the control and the csv
            t = int(parts[0])
            left = int(parts[1])
            right = int(parts[2])
            beam = int(parts[3])
            gx = float(parts[4])
            gy = float(parts[5])
            gz = float(parts[6])
            ax = float(parts[7])
            ay = float(parts[8])
            az = float(parts[9])
            heading = float(parts[10])

        except ValueError:
            continue

        #ODOMETRY
        #calculating delta left and right
        delta_left = left - last_left
        last_left = left # remeber this rows total so the next row can work out the how manny counts are new 
        delta_right = right - last_right
        last_right = right

        delta_p = MM_PER_COUNT*((delta_left + delta_right) / 2) # Δp = c × (Δn_L + Δn_R) / 2
        heading_encoders = heading_encoders + math.degrees((MM_PER_COUNT * ((delta_right - delta_left) / TRACK_MM))) # Δθ = c × (Δn_R − Δn_L) / W

        #Updates coordinates
        x_encoders = x_encoders + delta_p * math.cos(math.radians(heading_encoders)) # x = x + Δp × cos θ
        y_encoders = y_encoders + delta_p * math.sin(math.radians(heading_encoders)) # y = y + Δp × sin θ
        #Same delta p but uses the gyro heading to compare the 2 
        x_gyro = x_gyro + delta_p * math.cos(math.radians(heading))
        y_gyro = y_gyro + delta_p * math.sin(math.radians(heading))

        print(f"Time: {t}, x_encoders: {x_encoders:.2f}, y_encoders: {y_encoders:.2f}, x_gyro: {x_gyro:.2f}, y_gyro: {y_gyro:.2f}") # just temp for debuging 

        #Log the picos data + the power the Pi chose
        log.append((t,left,right,beam,left_power,right_power,gx,gy,gz,ax,ay,az,heading,heading_encoders,x_encoders,y_encoders,x_gyro,y_gyro))

        #Reached 1m?
        if ((left + right) / 2) >= TARGET and stopping == False:
            stopping = True # we are now sending S
            stop_time = time.time() # time when started stopping
            left_power = 0 # the log rows should show 0 during stopping cause power is off 
            right_power = 0
            print("1m Reached")

        #Skip the P control when stopping, leave after 0.5s
        if stopping == True:
            if time.time() - stop_time > 0.5:
                break
            else:
                continue    

        #P control
        error = left - right
        correction = KP * error
        if correction > MAX_CORRECTION:
            correction = MAX_CORRECTION
        if correction < - MAX_CORRECTION:
            correction = - MAX_CORRECTION
        left_power = SPEED - correction 
        right_power = SPEED + correction 
        left_power = round(left_power, 2)
        right_power = round(right_power, 2) # round keeps the messages short

finally:
    #Always stop the motors
    port.write("S\n".encode())
    with open(path, "w") as file: 
        file.write("time_ms,left,right,beam,left_power,right_power,gx,gy,gz,ax,ay,az,heading,heading_encoders,x_encoders,y_encoders,x_gyro,y_gyro\n")
        for t, l, r, b, lp, rp, gx, gy, gz, ax, ay, az, heading, heading_encoders, x_encoders, y_encoders, x_gyro, y_gyro in log:
            file.write(f"{t},{l},{r},{b},{lp},{rp},{gx},{gy},{gz},{ax},{ay},{az},{heading},{heading_encoders},{x_encoders},{y_encoders},{x_gyro},{y_gyro}\n")
    print(f"File Saved in: {path}")




