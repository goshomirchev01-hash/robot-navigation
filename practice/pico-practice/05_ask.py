from machine import Pin
import time

led = Pin(25, Pin.OUT)

number = int(input("How many times should the LED blink? "))
for x in range(number):
    led.on()
    time.sleep(1)
    led.off()
    time.sleep(1)
    
print("Done!")
