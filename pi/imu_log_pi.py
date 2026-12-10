# logs the Pico's data (encoders, ToF, IMU, heading) with the motors stopped, for the 2.5c hand turn tests. 
# Sends S to keep the Pico streaming. Saves data/stage_2/imu_testN.csv on Ctrl+C

import serial
import time 
import os

#File name
FOLDER = "/home/georgi/robot-navigation/data/stage_2"
run_number = 1
while f"imu_test{run_number}.csv" in os.listdir(FOLDER):
    run_number = run_number + 1
path = f"{FOLDER}/imu_test{run_number}.csv"
print(f"Saving to: {path}")

#Open the port and zero the Pico
port = serial.Serial("/dev/ttyACM0", 115200, timeout=1) # timeout=1 so readline gives up after 1s instead of waiting forever

#first Z after boot was lost in run24 (time started at 41651, heading not zeroed)
port.write("\n".encode()) #finishes off any half line the port-opening echo left in the Pico's buffer
time.sleep(0.2) # let the port settle before the command that matters
port.reset_input_buffer() # throws away any bytes already waiting in the Pi's receive buffer
port.write("Z\n".encode())

log = [] # every log is kept here and saved to the csv
left_power = 0 # always 0, logged so the csv mathces the run files
right_power = 0

#Main loop
try: 
    while True:
        #Send every loop even after a bad line so the Pico never goes quiet
        port.write("S\n".encode())# keep the Pico streaming with the motors off 
        #Read one line 
        line = port.readline().decode().strip()
    
        #Split it 
        parts = line.split(",")
        if len(parts) != 11: # Skip anything that isnt 11 values
            continue
        #Turn the text into numbers
        try: # using try here so that only clean lines reach the csv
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

        print(heading) # just temp for debuging 

        #Log the picos data + powers (0)
        log.append((t,left,right,beam,left_power,right_power,gx,gy,gz,ax,ay,az,heading))

finally:
    #Always stop the motors
    port.write("S\n".encode())
    with open(path, "w") as file: 
        file.write("time_ms,left,right,beam,left_power,right_power,gx,gy,gz,ax,ay,az,heading\n")
        for t, l, r, b, lp, rp, gx, gy, gz, ax, ay, az, heading in log:
            file.write(f"{t},{l},{r},{b},{lp},{rp},{gx},{gy},{gz},{ax},{ay},{az},{heading}\n")
    print(f"File Saved in: {path}")





