import serial
import time 

port = serial.Serial("/dev/ttyACM0", 115200, timeout=1)
print("sending D for 3 sec")
for x in range(200):
    port.write(("D 45 45" + "\n").encode())
    time.sleep(0.05)

print("Stopped sending, the LED should go off now")