#!/usr/bin/env python3
"""Safely power down the Raspberry Pi when a momentary switch is pressed.

Wire the switch between GPIO 7 (physical pin 26) and GND (physical pin 25).
Needs to run as root: see shutdown-button.service.
"""
import subprocess

from gpiozero import Button

# BCM GPIO number. gpiozero turns on the internal pull-up resistor for us.
BUTTON_PIN = 7

button = Button(BUTTON_PIN)
button.wait_for_press()
subprocess.run(["shutdown", "-h", "now"], check=True)
