from machine import Pin, PWM
import time

left_fwd = PWM(Pin(16))
left_fwd.freq(20000)
left_back = PWM(Pin(17))
left_back.freq(20000)

def forward(percent):
    left_fwd.duty_u16(int(percent / 100 * 65535))
    left_back.duty_u16(0)

def backward(percent):
    left_fwd.duty_u16(0)
    left_back.duty_u16(int(percent / 100 * 65535))
def stop():
    left_fwd.duty_u16(0)
    left_back.duty_u16(0)


try:
    comand = input(" forward/backward: ").strip().lower()
    if comand == "forward":
        forward(30)
        time.sleep(5)
    elif comand == "backward":
        backward(30)
        time.sleep(5)
    else: 
        print("I dont know that command")
finally:
    stop()
    print("Motors Stopped")


    
