from machine import Pin, PWM
import time

led = PWM(Pin(25))
led.freq(1000)

def set_power(percent):
    led.duty_u16(int(percent / 100 * 65535))

for x in range(0, 101, 5):
    set_power(x)
    time.sleep(0.5)

led.duty_u16(0)