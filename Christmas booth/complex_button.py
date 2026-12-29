#!/usr/bin/env python3
"""Take a photo when a button is pressed, using RPi.GPIO.

simple_button.py does the same job with less code.
"""
import subprocess
import time
from datetime import datetime
from pathlib import Path

import RPi.GPIO as GPIO

# Physical pin number (BCM GPIO 7), with the other side of the button to GND
BUTTON_PIN = 26

PHOTO_DIR = Path.home() / "webcam"
OVERLAY = Path(__file__).resolve().parent / "christmas.png"


def take_photo():
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    photo = PHOTO_DIR / datetime.now().strftime("%d-%m-%Y_%H-%M-%S.jpg")
    command = ["fswebcam", "-r", "640x480", "-D", "5", "-S", "2", "--no-banner"]
    if OVERLAY.exists():
        command += ["--overlay", str(OVERLAY)]
    subprocess.run(command + [str(photo)])


GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

try:
    while True:
        # The pull-up holds the pin high, so it reads low while pressed
        if GPIO.input(BUTTON_PIN) == GPIO.LOW:
            take_photo()
            time.sleep(5)
        time.sleep(0.05)
except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()
