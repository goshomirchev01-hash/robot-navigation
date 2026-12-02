import serial # loads the Pyserial toolbox, eveyrhing for talking through a cable leaves inside it  

port = serial.Serial("/dev/ttyACM0", 115200, timeout=1) # open the USB calbe to the Pico once and names it port 
#serial.Serial makes the connection 
#"/dev/ttyACM0" On Linux, every device shows up as a file, ttyACM is the name Linux gives USB devices that talk text, like the Pico
#"/dev/ttyACM0" 0 means the first one plugged in
#115200 is the speed in bits/s The Pico's USB actually runs at full USB speed whatever you put, but pyserial still wants a number, and 115200 is the usual one.
while True:
    comand = input("Comand: ")
    port.write((comand + "\n").encode())
    reply = port.readline().decode().strip()
    print(f"Pico says: {reply}")