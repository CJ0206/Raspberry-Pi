#!/usr/bin/env python3
"""Take a photo when a button is pressed, using gpiozero."""
import subprocess
from datetime import datetime
from pathlib import Path
from signal import pause

from gpiozero import Button

PHOTO_DIR = Path.home() / "webcam"
OVERLAY = Path(__file__).resolve().parent / "christmas.png"


def take_photo():
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    photo = PHOTO_DIR / datetime.now().strftime("%d-%m-%Y_%H-%M-%S.jpg")
    command = ["fswebcam", "-r", "640x480", "-D", "5", "-S", "2", "--no-banner"]
    if OVERLAY.exists():
        command += ["--overlay", str(OVERLAY)]
    subprocess.run(command + [str(photo)])


# BCM GPIO 7 (physical pin 26), with the other side of the button to GND
button = Button(7)
button.when_pressed = take_photo

try:
    pause()
except KeyboardInterrupt:
    pass
