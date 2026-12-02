import sys
import select
import time 
from machine import Pin

led = Pin(25, Pin.OUT)
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)
last_message = time.ticks_ms()

while True: 
    if poll.poll(0):
        line = sys.stdin.readline().strip()
        parts = line.split()

        if len(parts) == 3 and parts[0] == "D":
            left = int(parts[1])
            right = int(parts[2])
            led.on()
            last_message = time.ticks_ms()

        elif len(parts) == 1 and parts[0] == "S":
            led.off()
            last_message = time.ticks_ms()

        else:
            print(f"I dont know that command: {line}")

    if time.ticks_diff(time.ticks_ms(), last_message) > 200:
        led.off()

    time.sleep(0.01)

        