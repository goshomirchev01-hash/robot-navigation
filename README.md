# Robot navigation

My final year project for ENGR6001 (BEng Mechanical Engineering, Lancaster University), "Navigation using wireless IMUs and image analysis".

The robot is a small two-wheel delivery robot. The end goal is for it to find its way through a 1:6 scale model hospital in the uni maze by reading the signs with a camera and tracking its own movement with wheel encoders and an IMU.

## Hardware

- Raspberry Pi 5 (main computer)
- Raspberry Pi Pico 2 running MicroPython (motors and sensors)
- Two 6 V geared motors with encoders, 90 mm wheels
- VL53L5CX distance sensor at the front
- LSM6DSOX IMU
- Power bank with a 9 V USB-C trigger for the motors

## What is in this repo

- `pico/` is my robot code for the Pico: motor and encoder drivers, the 1 m straight drive with P control, ToF stop and stall detection, and the motor step test.
- `practice/pico-practice/` and `practice/pi-practice/` are the practice files I wrote while learning, numbered in the order I made them.

## Progress

- Stage 1 (done 26 Nov 2026): drives 1 m straight using the encoders, stops at an obstacle with the ToF sensor, stops if a wheel stalls, and logs every run to a CSV file.
- Step test (29 Nov 2026): first-order model of each motor from step tests, to design a proper speed controller.
- Stage 2 (in progress): the Pi sends drive commands to the Pico over USB, with a watchdog that stops the motors if the link drops.

## Note on AI

I wrote all the code in this repo myself. I used Claude (AI) explain new ideas and check my code. This README was drafted with its help.