import sys
import select
import time 
import motors
import encoders


poll = select.poll()
poll.register(sys.stdin, select.POLLIN)
last_message = time.ticks_ms()
encoders.zero()
start = time.ticks_ms() # never changes, it is for the time colum 
last_send = time.ticks_ms() # for the 20 ms timer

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

        #send data only when the Pi is is talking to prevent linux echoing our data back when port opens
        if time.ticks_diff(time.ticks_ms(), last_send) >= 20 and time.ticks_diff(time.ticks_ms(), last_message) < 200: #send data only when the Pi is is talking to prevent linux echoing our data back when port opens
            left_count, right_count = encoders.read()
            time_since_start = time.ticks_diff(time.ticks_ms(), start)
            print(f"{time_since_start},{left_count},{right_count}")
            last_send = time.ticks_ms()

        time.sleep(0.01)

finally:
    motors.stop()