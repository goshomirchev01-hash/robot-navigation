#Counts both wheels ticks in the backround

from machine import Pin

left_count = 0
right_count = 0

def left_tick(pin):
    global left_count # when changing a variable inside a function Python assumes a new private box that only leaves inside the function and it would vanish
                      # continueing from global, .... global says no i mean the left_count box outcide the function 
    if pin.value()==left_b.value():
        left_count = left_count + 1 
    else:
        left_count = left_count - 1


def right_tick(pin):
    global right_count 
    if pin.value()==right_b.value():
        right_count = right_count -1 #right motor is mirrod, so it counts are flipped to make forward = up
    else:
        right_count = right_count +1 


def read():
    return left_count, right_count # HANDING back the value to whoever asked, GLOBAL aslo gives permission to change it 


def zero():
    global right_count, left_count #using global again so it can change the counter eveyrwhere outcide the function 
    right_count = 0
    left_count = 0
    

left_a = Pin(10, Pin.IN, Pin.PULL_UP) # Pin.IN means its an input, instead of switching it on or off. A built in resistor that holds the pin at high whenever the encoder isnt pulling it low, it is there to prevent float and give random readings
left_b = Pin(11, Pin.IN, Pin.PULL_UP)
left_a.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=left_tick, hard=True) # left_a, whever you rise or fall imediatly run left_tick.  irq is interupt request (drop what youre doing and do this now) trigger (when to interupt) | (means "or") hard true (run it instantly) 

right_a = Pin(12, Pin.IN, Pin.PULL_UP)
right_b = Pin(13, Pin.IN, Pin.PULL_UP)
right_a.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=right_tick, hard=True)