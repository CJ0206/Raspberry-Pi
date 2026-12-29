#!/usr/bin/env python3
"""Pulse an LED using RPi.GPIO. Press Ctrl + C to exit.

simple_LED_breathe.py does the same job with less code.
"""
import time

import RPi.GPIO as GPIO

# Physical pin number (BCM GPIO 15)
LED_PIN = 10

GPIO.setmode(GPIO.BOARD)
GPIO.setup(LED_PIN, GPIO.OUT, initial=GPIO.LOW)

pwm = GPIO.PWM(LED_PIN, 1000)  # 1 kHz
pwm.start(0)                   # Start with the LED off

try:
    while True:
        for duty_cycle in range(0, 101, 5):     # Fade in
            pwm.ChangeDutyCycle(duty_cycle)
            time.sleep(0.05)
        time.sleep(1)
        for duty_cycle in range(100, -1, -5):   # Fade out
            pwm.ChangeDutyCycle(duty_cycle)
            time.sleep(0.05)
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    pwm.stop()
    GPIO.output(LED_PIN, GPIO.LOW)  # LED off
    GPIO.cleanup()
