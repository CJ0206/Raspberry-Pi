#!/usr/bin/env python3
"""Pulse an LED using gpiozero. Press Ctrl + C to exit."""
from signal import pause

from gpiozero import PWMLED

# BCM GPIO 15 (physical pin 10)
led = PWMLED(15)

led.pulse()

try:
    pause()
except KeyboardInterrupt:
    pass
