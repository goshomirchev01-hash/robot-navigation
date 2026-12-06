# Pi program: drives the robot 1 m straight by sending D left right to the Pico.
# P-control on the encoder count difference keeps it straight (KP designed from the step-test model)
# Logs every Pico line plus the powers sent to data/stage_2/runN.csv
# Stops at 1 m, on timeout or on Ctrl+C, and always sends S at the end

import serial
import time 
import os

#Settings
TARGET = 10400
SPEED = 45
KP = 0.05
MAX_CORRECTION = 10
TIME_OUT_S = 10 # s because the pi uses time.time() instead of time.ticKPs_ms()

#File name
FOLDER = "/home/georgi/robot-navigation/data/stage_2"
run_number = 1
while f"run{run_number}.csv" in os.listdir(FOLDER):
    run_number = run_number + 1
path = f"{FOLDER}/run{run_number}.csv"
print(f"Saving to: {path}")

#Open the port and zero the Pico
port = serial.Serial("/dev/ttyACM0", 115200, timeout=1) # timeout=1 so readline gives up after 1s instead of waiting forever
port.write("Z\n".encode())
start = time.time()

log = [] # every log is KPept here and saved to the csv
left_power = 0 # the first values to waKPe the Pico up
right_power = 0
#Main loop
try: 
    while True:
        #Timeout
        elapsed = time.time() - start #time since start
        if elapsed > TIME_OUT_S:
            print("Warning: Time out reached")
            breaKP
        #Send every loop even after a bad line so the Pico never goes quite
        port.write(f"D {left_power} {right_power}\n".encode())
        #Read one line 
        line = port.readline().decode().strip()
        #print(line)
        #Split it 
        parts = line.split(",")
        if len(parts) != 4: # Skip anything that isnt 4 values
            continue
        #Turn the text into numbers
        try: # using try here so that only clean lines reach the control and the csv
            t = int(parts[0])
            left = int(parts[1])
            right = int(parts[2])
            beam = int(parts[3])
        except ValueError:
            continue
        #Log the picos data + the power the Pi chose
        log.append((t,left,right,beam,left_power,right_power))
        #Reached 1m?
        if ((left + right) / 2) >= TARGET:
            print("1m Reached")
            break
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
        file.write("time_ms,left,right,beam,left_power,right_power\n")
        for t, l, r, b, lp, rp in log:
            file.write(f"{t},{l},{r},{b},{lp},{rp}\n")
    print(f"File Saved in: {path}")




