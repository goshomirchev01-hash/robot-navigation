import sys
import select
import time 
from machine import Pin

led = Pin(25, Pin.OUT)
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)

while True: 
    if poll.poll(0):
        line = sys.stdin.readline().strip()
        if line == "ON":
            led.on()
            print("LED is ON")
        elif line == "OFF":
            led.off()
            print("LED is OFF")
        else:
            print(f"I dont know what that comand is {line}")
    time.sleep(0.05)

        