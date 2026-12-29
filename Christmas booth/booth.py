#!/usr/bin/env python3
"""Christmas photo booth: press the button, get a countdown and a photo."""
import os
import subprocess
from datetime import datetime
from pathlib import Path
from signal import pause
from time import sleep

from gpiozero import PWMLED, Button
from PIL import Image

# BCM GPIO numbers. Type "pinout" into the terminal to find your pin numbers
LED_PIN = 15
BUTTON_PIN = 7

COUNTDOWN = 5
PHOTO_DIR = Path.home() / "webcam"

# Optional picture frame, kept in the same folder as this script
OVERLAY = Path(__file__).resolve().parent / "christmas.png"

# Tell people where they can find their photo afterwards
PHOTO_LOCATION = "XXXXXXX"


def show(message):
    """Clear the screen and print a message in bold."""
    os.system("clear")
    print(f"\n\n\n\n\n\033[1m{message}\033[0m")


def capture():
    """Take a photo and return its path, or None if it failed."""
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    photo = PHOTO_DIR / datetime.now().strftime("%d-%m-%Y_%H-%M-%S.jpg")
    command = ["fswebcam", "-r", "640x480", "-S", "2", "--no-banner"]
    if OVERLAY.exists():
        command += ["--overlay", str(OVERLAY)]
    subprocess.run(command + [str(photo)])
    # Check for the file itself, in case the camera failed without an error
    return photo if photo.exists() else None


def take_photo():
    show("We will take your photo in:")
    sleep(2)
    for count in range(COUNTDOWN, 0, -1):
        print(count)
        sleep(1)

    show("Smile!")
    sleep(2)

    photo = capture()
    if photo:
        Image.open(photo).show()
        show("Your photo has been saved!\n\n"
             f"Your photo will be available from {PHOTO_LOCATION}")
    else:
        show("Sorry, that didn't work. Please check the camera and try again.")
    sleep(10)

    show("Push button to take photograph")


led = PWMLED(LED_PIN)
button = Button(BUTTON_PIN)

show("Push button to take photograph")

# Pulse the LED, and take a photo when the button is pressed
led.pulse()
button.when_pressed = take_photo

try:
    pause()
except KeyboardInterrupt:
    pass
