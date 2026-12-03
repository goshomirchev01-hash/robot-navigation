#read one character at a time so a half line can never freeze the loop (and the watchdog)
import sys
import select
import time

poll = select.poll() # make a checker that can tell if data is waiting, without stopping the program
poll.register(sys.stdin, select.POLLIN) #watch the USB input (sys.stdin) for "data has arrived" (POLLIN)
buffer = "" #collects characters untill a full line has arrived

while True: 
    while poll.poll(0): # while (not if) grab every character thats waiting not just one
        char = sys.stdin.read(1) # reads one character, never waits for a hwole line 
        if char == "\n" or char == "\r": # if character is a enter 
            if buffer.strip() != "": # only print real lines (skip empty Enters)
                print(f"Got line: {buffer.strip()}")

            buffer = "" # start collecting the next line 
        else:
            buffer = buffer + char # add the character to the end of the line so far 

    time.sleep(0.01)