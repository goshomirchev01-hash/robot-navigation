from machine import Pin
import time

led = Pin(25, Pin.OUT)


def blink(seconds):
    led.on()
    time.sleep(seconds)
    led.off()
    time.sleep(seconds)


for x in range(3):
    blink(0.2)

for x in range(3):
    blink(1)

for x in range(3):
    blink(0.2)

print("Done!")