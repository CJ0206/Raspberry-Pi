#!/usr/bin/env python3
"""Turn all the relays on and off together.

Press Ctrl + C to exit.
"""
from time import sleep

from gpiozero import OutputDevice

# BCM GPIO numbers wired to IN1, IN2, IN3 and IN4
PINS = [2, 3, 4, 17]

# Seconds to wait between steps
SLEEP_TIME = 0.5

# These relay boards are "active low": the relay is on when the pin is low.
# If your board works the other way round, change this to True.
ACTIVE_HIGH = False

relays = [OutputDevice(pin, active_high=ACTIVE_HIGH) for pin in PINS]

try:
    while True:
        for relay in relays:
            relay.on()
        sleep(SLEEP_TIME)
        for relay in relays:
            relay.off()
        sleep(SLEEP_TIME)
except KeyboardInterrupt:
    pass
finally:
    for relay in relays:
        relay.off()
        relay.close()
    print("Goodbye!")
