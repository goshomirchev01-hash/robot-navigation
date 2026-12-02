from machine import Pin, PWM

left_fwd = PWM(Pin(19))
left_fwd.freq(20000)
left_back = PWM(Pin(18))
left_back.freq(20000)
right_fwd = PWM(Pin(16))
right_fwd.freq(20000)
right_back = PWM(Pin(17))
right_back.freq(20000)

#REMEBER TO ADD TWO BLANK LINES AFTER EACH FUNCTION, IT MAKES IT EASIER TO READ AND UNDERSTAND


def stop():
    left_fwd.duty_u16(0)
    left_back.duty_u16(0)
    right_fwd.duty_u16(0)
    right_back.duty_u16(0)


def drive(left, right):
    if abs(left) > 65 or abs(right) > 65:
        print("Percent too high, stopping motors")
        stop()
    else:
        if left > 0:
            left_fwd.duty_u16(int(left / 100 * 65535))
            left_back.duty_u16(0)
        else:
            left_fwd.duty_u16(0)
            left_back.duty_u16(int(abs(left) / 100 * 65535)) # abs(left...) means it can take nageative values for going backwards and still use the same math to work
    
        if right > 0:
            right_fwd.duty_u16(int(right / 100 * 65535))
            right_back.duty_u16(0)
        else:
            right_fwd.duty_u16(0)
            right_back.duty_u16(int(abs(right) / 100 * 65535))
