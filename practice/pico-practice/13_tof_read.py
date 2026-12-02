import time
import pimoroni_i2c # pimoroni 2 way comunication bus
import breakout_vl53l5cx # imports the driver for the sensor

i2c = pimoroni_i2c.PimoroniI2C(sda=6, scl=7, baudrate=1000000) # baudeate is the speed of the bus, 1Mhz is the max speed for this sensor
print("starting sensor.....")
sensor = breakout_vl53l5cx.VL53L5CX(i2c) 
sensor.set_resolution(breakout_vl53l5cx.RESOLUTION_4X4)
sensor.set_ranging_frequency_hz(15) # 15 readings a second (4x4 can go up to 60)
sensor.start_ranging() # start the sensor
print ("sensor running")

while True:
    if sensor.data_ready():
        distance = sensor.get_data().distance
        beam = min(distance[5], distance[6], distance[9], distance[10]) # gettingt the distance from the 4 center beams only, using min we get the smallest distance from the 4
        print(f"Distance: {beam}mm")
    time.sleep_ms(5)




















