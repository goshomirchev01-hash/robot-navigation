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

- `pico/` is my robot code for the Pico: motor and encoder drivers, the Stage 1 straight drive with P control, ToF stop and stall detection, the motor step test, and `main.py`, which takes drive commands from the Pi and streams back the encoders, ToF and IMU.
- `pi/` is my robot code for the Pi: `drive_1m_pi.py` (1 m straight with the model-designed steering gain, live odometry and CSV logging), `drive_L_pi.py` (the L-route test) and `imu_log_pi.py`.
- `data/` has the CSV log of every run, from Stage 1, the step test and Stage 2.
- `practice/pico-practice/` and `practice/pi-practice/` are the practice files I wrote while learning, numbered in the order I made them.

## Progress

- Stage 1 (done 26 Nov 2026): drives 1 m straight using the encoders, stops at an obstacle with the ToF sensor, stops if a wheel stalls, and logs every run to a CSV file.
- Step test (29 Nov 2026): first-order model of each motor from step tests (gain about 58 counts/s per % power, time constant about 81-91 ms).
- Pi to Pico link (3 Dec 2026): the Pi sends drive commands to the Pico over USB serial, and a 200 ms watchdog stops the motors if the link drops.
- Steering from the model (4-6 Dec 2026): steering gain designed for a damping ratio of 0.7 and checked in Simulink at the Pi's 24 ms loop. Floor runs matched the prediction within about 5%, and drift over 1 m fell from about 170 mm to 3-24 mm.
- IMU heading (7 Dec 2026): gyro heading with bias removed at start-up. Against tape it was out by 0.52 degrees on average, against 0.98 degrees for the encoders.
- Odometry and L-route (10 Dec 2026): live x, y and heading from both encoders and gyro. After a 1.5 m L-route the position was about 60 mm out, mostly from wheel slip after the spin.
- Next (planned): spin controller and PI speed loop designed from models, cameras with ArUco markers, then a complementary filter and a Kalman filter.

## Note on AI

I wrote all the code in this repo myself. I used Claude (AI) to explain new ideas and check my code. This README was drafted with its help.
