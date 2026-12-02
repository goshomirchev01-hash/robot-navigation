import sys # need it to be abble to send and receive data from the Pico and to the Pi using sys.stdin and sys.stdout
import select # i need it for select.poll() to be abble to check if there is data to be read without stopping the program 
import time

poll = select.poll() # checks to see if a message has arrived from the Pi to the Pico
poll.register(sys.stdin, select.POLLIN) # tell the checker which box to check and what to look for 
#sys.stdin is the USB input from the Pi to Pico
#selrct.POLLIN data has aarived and is ready to be read

count = 0 # is so we know that if the number keeps going up then the program isnt frozen 
while True:
    if poll.poll(0): # check if there anything to read, the 0 means wait 0 ms to answer. 
        #This is the key line that makes the Pico not freeze when there is no input from the Pi. 
        # If you remove the 0 then the program will freeze until it gets a message from the Pi.
        line = sys.stdin.readline().strip() # Reads the line from the Pi and removed the \n at the start and end
        print("You sent: ", line) 
    count = count + 1 # so the counts keeps going up we know the program is running
    print("Still running ", count)
    time.sleep(5)

