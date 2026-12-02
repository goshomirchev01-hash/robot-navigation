from machine import Pin
import time

led = Pin(25, Pin.OUT)

wait = 6
for x in range(5):
    wait = wait - 1
    led.on()
    time.sleep(wait)
    led.off()
    time.sleep(wait)

print("Done!")

