#drive 1m spins left 90 and drive 0.5m

import serial
import time 
import os
import math

#Settings
TARGET = 10400
SPEED = 45
KP = 0.05
MAX_CORRECTION = 10
TIME_OUT_S = 15 # s three moves plus pauses takes about 10s 
MM_PER_COUNT = 0.0962 # distance covered by wheel in 1 encoder count
TRACK_MM = 174 # track width
SPIN_COUNTS = 1421 # 90 deg on the spot = pi × W / 4 = pi × 174 / 4 = 136.7 mm and /0.0962 mm/count =====> 1421 counts
SPIN_SPEED = 40 # the min speed for the motors
LEG2_COUNTS = 5200 # 0.5m (10400 counts oer meter)
PAUSE_S = 0.5 # pause in between mooves 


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
stage = 1 # 1 straight, 2 pause, 3 spin, 4 pause, 5 straight, 6 final stop
stage_time = 0 # when the current pause started
start_left = 0 # counts at the current moove
start_right = 0 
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
        #S during the pauses and the final stop, so the wheels stay off, D while a move is running
        if stage in [2, 4, 6]:
            port.write("S\n".encode())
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

        moved_left = left - start_left # counts since move began
        moved_right = right - start_right

        #Log the picos data + the power the Pi chose
        log.append((t,left,right,beam,left_power,right_power,gx,gy,gz,ax,ay,az,heading,heading_encoders,x_encoders,y_encoders,x_gyro,y_gyro,stage))

        #STAGE CHAIN
        if stage == 1 or stage == 5:# straight leg with P control keeping it straight
            if stage == 1:
                goal = TARGET
            else:
                goal = LEG2_COUNTS

            if (moved_left + moved_right) / 2 >= goal:
                left_power = 0 # so the log shows 0 while stopped; the S itself is sent at the top of the loop
                right_power = 0 
                stage_time = time.time()
                stage = stage + 1 # stage 1 becomes stage 2, stage 5 becomes stage 6 
                print("Leg done")
            else: #P control
                error = moved_left - moved_right
                correction = KP * error
                if correction > MAX_CORRECTION:
                    correction =  MAX_CORRECTION
                if correction < -MAX_CORRECTION:
                    correction = - MAX_CORRECTION

                left_power = SPEED - correction 
                right_power = SPEED + correction 
                left_power = round(left_power, 2)
                right_power = round(right_power, 2)

        elif stage == 2 or stage == 4: # Pause, wait for the robot to fully stop before next move 
            left_power = 0
            right_power = 0

            if time.time() - stage_time > PAUSE_S:
                start_left = left # next move counts from here 
                start_right = right
                stage = stage + 1 

        elif stage == 3: # Spin left 90 deg
            left_power = -SPIN_SPEED
            right_power = SPIN_SPEED

            if (moved_right - moved_left) / 2 >= SPIN_COUNTS:
                left_power = 0
                right_power = 0 
                stage_time = time.time()
                stage = 4
                print("Spin done")

        elif stage == 6: # Fianl stop, keep logging while it coasts then finish
            left_power = 0
            right_power = 0  
            if time.time() - stage_time > PAUSE_S:
                break  

finally:
    #Always stop the motors
    port.write("S\n".encode())
    with open(path, "w") as file: 
        file.write("time_ms,left,right,beam,left_power,right_power,gx,gy,gz,ax,ay,az,heading,heading_encoders,x_encoders,y_encoders,x_gyro,y_gyro,stage\n")
        for t, l, r, b, lp, rp, gx, gy, gz, ax, ay, az, heading, heading_encoders, x_encoders, y_encoders, x_gyro, y_gyro,stage in log:
            file.write(f"{t},{l},{r},{b},{lp},{rp},{gx},{gy},{gz},{ax},{ay},{az},{heading},{heading_encoders},{x_encoders},{y_encoders},{x_gyro},{y_gyro},{stage}\n")
    print(f"File Saved in: {path}")




