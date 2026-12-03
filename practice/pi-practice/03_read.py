import serial

port = serial.Serial("/dev/ttyACM0", 115200, timeout=1)

while True:
    port.write(("S" + "\n").encode()) # tells the Pico im here, motors stopped so it keeps sending data 
    line = port.readline().decode().strip()
    print(line)
    