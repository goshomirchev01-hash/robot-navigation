#Step test: we run the at a steady 40% untill the speed settles and then we jump to 60%. 
#the wheels cant get there instantly, so it curves up to the new value. frim that we read the 2 new numbers
#per wheel : how much faster it ends up per 1% of power (K) and how long it takes to get the 63% of the way there (tau)
# that will let us design the speed controller instead of guessing K

import time
import motors
import encoders
import pimoroni_i2c
import breakout_vl53l5cx
import os 

run_number = 1
while (f"step{run_number}.csv") in os.listdir():
    run_number = run_number + 1
file_name = (f"step{run_number}.csv")
print(f"Saving file as {file_name}")

LOW_POWER = 40
HIGH_POWER = 60 
STEP_TIME_MS = 1000
END_TIME_MS = 3000
TIMEOUT_MS = 5000
STALL_TIME_MS = 300
STOP_DISTANCE_MM = 150

print("Initialising Tof sensor.....")
i2c = pimoroni_i2c.PimoroniI2C(sda=6, scl=7, baudrate=1000000)
sensor = breakout_vl53l5cx.VL53L5CX(i2c)
sensor.set_resolution(breakout_vl53l5cx.RESOLUTION_4X4)
sensor.set_ranging_frequency_hz(15)
sensor.start_ranging()
print("Tof sensor ready")

encoders.zero()
start = time.ticks_ms()
left_last = 0
right_last = 0
left_moved_ms = start
right_moved_ms = start
log = []
beam = -1

try:
    while True:
        left, right = encoders.read()
        now = time.ticks_ms()
        elapsed = time.ticks_diff(now, start)
        if elapsed >= END_TIME_MS:
            print("Elaprsed time reached end time")
            break

        if elapsed > TIMEOUT_MS:
            print("Warning: Time out reched")
            break

        if left != left_last:
            left_last = left
            left_moved_ms = now
        if time.ticks_diff(now, left_moved_ms) > STALL_TIME_MS:
            print("Warning: left wheel stalled")
            break

        if right != right_last:
            right_last = right
            right_moved_ms = now
        if time.ticks_diff(now, right_moved_ms) > STALL_TIME_MS:
            print("Warning: right wheel stalled")
            break
        if elapsed < STEP_TIME_MS:
            power = LOW_POWER
        else:
            power = HIGH_POWER
        motors.drive(power, power)

        log.append((elapsed, left, right, power, power, beam))

        if sensor.data_ready():
            distance = sensor.get_data().distance
            beam = min(distance[5], distance[6], distance[9], distance[10])
            if beam < STOP_DISTANCE_MM:
                print(f"Warning: Distance = {beam}")
                break

        time.sleep_ms(5)

finally: 
    motors.stop()
    time.sleep(0.5)
    print("Motors Stopped")

left, right = encoders.read()
print(f"Final encoder readings:{left}|{right}|Difference: {left-right}")
with open(f"step{run_number}.csv", "w") as file:
    file.write("time_ms,left,right,left_power,right_power,beam\n")
    for t,l,r,lp,rp,b in log:
        file.write(f"{t},{l},{r},{lp},{rp},{b}\n")
print("File saved as: ",file_name)
            

