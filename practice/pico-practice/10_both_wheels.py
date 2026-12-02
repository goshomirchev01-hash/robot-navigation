from machine import Pin, PWM
import time

left_fwd = PWM(Pin(16))
left_fwd.freq(20000)
left_back = PWM(Pin(17))
left_back.freq(20000)
right_fwd = PWM(Pin(19))
right_fwd.freq(20000)
right_back = PWM(Pin(18))
right_back.freq(20000)

#REMEBER TO ADD TO BLANK LINES AFTER EACH FUNCTION, IT MAKES IT EASIER TO READ AND UNDERSTAND
def forward(percent):
    if percent > 65:
        print("Percent too high, stopping motors")
        stop()
    else:
        left_fwd.duty_u16(int(percent / 100 * 65535))
        right_fwd.duty_u16(int(percent / 100 * 65535))
        left_back.duty_u16(0)
        right_back.duty_u16(0)


def backward(percent):
    if percent > 65:
        print("Percent too high, stopping motors")
        stop()
    else:
        left_fwd.duty_u16(0)
        right_fwd.duty_u16(0)
        left_back.duty_u16(int(percent / 100 * 65535))
        right_back.duty_u16(int(percent / 100 * 65535))

    
def stop():
    left_fwd.duty_u16(0)
    left_back.duty_u16(0)
    right_fwd.duty_u16(0)
    right_back.duty_u16(0)



try:
    command = input(" forward/backward: ").strip().lower()
    if command == "forward":
        forward(60)
        time.sleep(10)
    elif command == "backward":
        backward(60)
        time.sleep(10)
    else: 
        print("I dont know that command")
finally:
    stop()
    print("Motors Stopped")
