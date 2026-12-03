import sys
import select
import time 
import motors

poll = select.poll()
poll.register(sys.stdin, select.POLLIN)
last_message = time.ticks_ms()

try:
    while True: 
        if poll.poll(0):
            line = sys.stdin.readline().strip()
            parts = line.split()

            if len(parts) == 3 and parts[0] == "D":
                left = int(parts[1])
                right = int(parts[2])
                motors.drive(left, right)
                last_message = time.ticks_ms()

            elif len(parts) == 1 and parts[0] == "S":
                motors.stop()
                last_message = time.ticks_ms()

            else:
                print(f"I dont know that command: {line}")

        if time.ticks_diff(time.ticks_ms(), last_message) > 200:
            motors.stop()

        time.sleep(0.01)

finally:
    motors.stop()