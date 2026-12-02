import time
import motors
import pimoroni_i2c
import breakout_vl53l5cx

STOP_DISTANCE_MM = 150
SPEED = 45
TIME_OUT_MS = 10000

i2c = pimoroni_i2c.PimoroniI2C(sda=6, scl=7, baudrate=1000000) # baudeate is the speed of the bus, 1Mhz is the max speed for this sensor
print("starting sensor.....")
sensor = breakout_vl53l5cx.VL53L5CX(i2c) 
sensor.set_resolution(breakout_vl53l5cx.RESOLUTION_4X4)
sensor.set_ranging_frequency_hz(15) # 15 readings a second (4x4 can go up to 60)
sensor.start_ranging() # start the sensor
print ("sensor running")

start = time.ticks_ms()

try:
    motors.drive(SPEED, SPEED)
    while True:
            if time.ticks_diff(time.ticks_ms(), start) > TIME_OUT_MS: # time.ticks_ms is the time now, so time.ticks_diff looks at the difference between now and start and compares to TIME OUT
                print("Warning: Time out reached, stopping motors")
                break
            if sensor.data_ready(): 
                distance = sensor.get_data().distance
                beam = min(distance[5], distance[6], distance[9], distance[10])
                print(f"Distance: {beam}mm")
                if beam < STOP_DISTANCE_MM:
                    print("Warning: Object detencted ")
                    break
            time.sleep_ms(5)

finally:
    motors.stop()
    print("Motors Stopped")

