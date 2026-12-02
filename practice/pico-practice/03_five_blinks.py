from machine import Pin
import time

led = Pin(25, Pin.OUT)

for x in range(5):
    led.on()
    time.sleep(1)
    led.off()
    time.sleep(1)

print("Done!")
