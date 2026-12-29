# Raspberry Pi

Guides, scripts and settings I have written or used on my Raspberry Pis.

## Contents

**Aircraft tracking (ADS-B)**
* [Install dump1090-fa, 360Radar, and FR24](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md)
* [Update 360Radar, FR24 and dump1090](Update%20360radar%20feeder%20with%20dump1090-multability.md), including moving from dump1090-mutability

**Screens**
* [Turn a DSI screen on and off on a schedule](/scripts/Screen%20brightness%20toggle.md)
* [Force HDMI](#force-hdmi)
* [Disable screen sleep](#disable-screen-sleep)

**GPIO projects**
* [Power down with a momentary switch](#power-down-with-a-momentary-switch)
* [Test a 4 channel relay](#test-a-4-channel-relay)
* [Christmas photo booth](#christmas-photo-booth)
* [Display GPIO pins](#display-gpio-pins)

**Other**
* [Install RPi-Monitor with Wi-Fi stats](Install%20rpi-monitor%20to%20show%20wifi%20stats.md)
* [Add voice shutdown and reboot to AIY](#add-voice-shutdown-and-reboot-to-aiy)
* [Clear terminal history](#clear-terminal-history)

## Before you start

* Bring your Pi up to date with `sudo apt update` and `sudo apt full-upgrade`.
* The Python scripts need Python 3. Most use gpiozero, which you can install with `sudo apt install python3-gpiozero python3-lgpio`.
* To save and close a file in `nano`, press Ctrl + X, then Y, then Enter.

---
## Force HDMI

If a Raspberry Pi starts without a screen connected, it may not send any video over HDMI when you plug one in later. You can make it act as if a screen is always connected.

#### Raspberry Pi OS Bookworm and newer

These use the KMS graphics driver, which [ignores the old `hdmi_force_hotplug` setting](https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-004341-WP-2-Troubleshooting%20KMS%20HDMI%20output.pdf). Edit `cmdline.txt` instead:

```
sudo nano /boot/firmware/cmdline.txt
```

Add this to the end of the existing line, after a space. Everything in this file must stay on one line.

```
video=HDMI-A-1:1920x1080@60D
```

* `HDMI-A-1` is the first HDMI port. Use `HDMI-A-2` for the second port on a Pi 4 or 5.
* `1920x1080@60` is the resolution and refresh rate. Choose one that your screen supports.
* `D` makes the Pi treat the screen as connected.

Then reboot:

```
sudo reboot
```

#### Older releases

Edit `config.txt`:

```
sudo nano /boot/config.txt
```

and uncomment or add these lines:

```
hdmi_force_hotplug=1
hdmi_group=1
hdmi_mode=5
hdmi_drive=2
```

Mode 5 is 1080i. Use `hdmi_mode=16` for 1080p at 60 Hz. The other options are in the [legacy config.txt documentation](https://www.raspberrypi.com/documentation/computers/legacy_config_txt.html), and [my old file is here](/boot/config.txt) as an example.

---
## Disable screen sleep

On Raspberry Pi OS with desktop, run:

```
sudo raspi-config
```

Choose **Display Options**, then **Screen Blanking**, then **No**, and reboot.

On older releases without that option, edit the LightDM settings:

```
sudo nano /etc/lightdm/lightdm.conf
```

In the `[Seat:*]` section, find the line that starts `#xserver-command` and change it to:

```
xserver-command=X -s 0 -dpms
```

Then reboot. This only works on desktops that use X11, not Wayland.

---
## Power down with a momentary switch

[shutdown.py](/scripts/shutdown.py) safely powers down your Raspberry Pi when you press a button.

#### Hardware
* A Raspberry Pi. I used a [Model B v1.2](https://www.amazon.co.uk/Raspberry-Pi-Model-512MB-RAM/dp/B008PT4GGC)
* A [momentary switch](https://www.amazon.co.uk/dp/B016YIYAH0)

Connect the switch between GPIO 7 (pin 26) and GND (pin 25). These are the same pins on 26-pin and 40-pin models. GPIO 7 is also used by SPI, so choose another pin if you have SPI turned on.

![GPIO pin out](https://elinux.org/images/8/80/Pi-GPIO-header-26-sm.png)

#### Install

Download the script and its service:

```
sudo apt install python3-gpiozero python3-lgpio
sudo wget -O /usr/local/bin/shutdown.py https://raw.githubusercontent.com/CJ0206/Raspberry-Pi/master/scripts/shutdown.py
sudo wget -O /etc/systemd/system/shutdown-button.service https://raw.githubusercontent.com/CJ0206/Raspberry-Pi/master/scripts/shutdown-button.service
```

Start it now and at every boot:

```
sudo systemctl daemon-reload
sudo systemctl enable --now shutdown-button.service
```

Check it is running:

```
systemctl status shutdown-button.service
```

If you used my older instructions, also remove the `shutdown.py` line from `/etc/rc.local`.

#### Without a script

Raspberry Pi OS can do this by itself. Add this line to `/boot/firmware/config.txt` (`/boot/config.txt` on older releases) and reboot:

```
dtoverlay=gpio-shutdown,gpio_pin=7
```

If you connect the switch to GPIO 3 (pin 5) and GND (pin 6) and use `dtoverlay=gpio-shutdown` instead, the same button also turns the Pi back on. You can't do that while using GPIO 3 for the relays below.

---
## Test a 4 channel relay

[These scripts](/scripts/4%20Channel%20Relay/) test a four channel relay board. Disconnect anything you have wired to the relays first, as they switch on and off quickly.

#### Hardware
* A Raspberry Pi. I used a [Model B v1.2](https://www.amazon.co.uk/Raspberry-Pi-Model-512MB-RAM/dp/B008PT4GGC)
* [4 channel relay](https://www.ebay.co.uk/itm/222433474124)
* [Jumper cables](https://www.ebay.co.uk/itm/182307853751)

#### Wiring

| Relay board | Raspberry Pi |
| --- | --- |
| VCC | 5V (pin 2) |
| GND | GND (pin 6) |
| IN1 | GPIO 2 (pin 3) |
| IN2 | GPIO 3 (pin 5) |
| IN3 | GPIO 4 (pin 7) |
| IN4 | GPIO 17 (pin 11) |

![GPIO pin out](https://elinux.org/images/8/80/Pi-GPIO-header-26-sm.png)

#### Scripts

| Script | What it does |
| --- | --- |
| [RelayTest1.py](/scripts/4%20Channel%20Relay/RelayTest1.py) | Turns the relays on one by one, then turns them all off and exits |
| [RelayTest2.py](/scripts/4%20Channel%20Relay/RelayTest2.py) | Runs through the relays one by one until you press Ctrl + C |
| [RelayTest3.py](/scripts/4%20Channel%20Relay/RelayTest3.py) | Turns all the relays on and off together until you press Ctrl + C |

Run one with:

```
python3 RelayTest1.py
```

To change the speed, edit `SLEEP_TIME`, which is the number of seconds between steps. If your relays are on when they should be off, change `ACTIVE_HIGH` to `True`.

---
## Christmas photo booth

[These scripts](/Christmas%20booth/) take a photo with a USB webcam when you press a button.

Connect a button between GPIO 7 (pin 26) and GND. Connect an LED, with a resistor of around 330 ohms, between GPIO 15 (pin 10) and GND.

```
sudo apt install fswebcam python3-gpiozero python3-lgpio python3-pil
python3 booth.py
```

| Script | What it does |
| --- | --- |
| [booth.py](/Christmas%20booth/booth.py) | The full booth: pulsing LED, countdown, photo and preview |
| [simple_button.py](/Christmas%20booth/simple_button.py) | Just the button, using gpiozero |
| [complex_button.py](/Christmas%20booth/complex_button.py) | Just the button, using RPi.GPIO |
| [simple_LED_breathe.py](/Christmas%20booth/simple_LED_breathe.py) | Just the LED, using gpiozero |
| [complex_LED_breathe.py](/Christmas%20booth/complex_LED_breathe.py) | Just the LED, using RPi.GPIO |

Photos are saved in the `webcam` folder in your home folder. To add a frame, put a 640x480 transparent PNG called `christmas.png` in the same folder as the script.

RPi.GPIO doesn't work on a Raspberry Pi 5. To run the two "complex" scripts on one, replace it with `sudo apt install python3-rpi-lgpio`.

The booth is shared under a [Creative Commons BY-NC-SA 4.0 licence](/Christmas%20booth/copyright.md).

---
## Display GPIO pins

To see the pin out of your Raspberry Pi:

```
pinout
```

For plain text without colours:

```
pinout --monochrome
```

To see a different model, give its [revision code](https://elinux.org/RPi_HardwareHistory):

```
pinout -r 000d
```

If the command isn't found, install it with `sudo apt install python3-gpiozero`.

---
## Add voice shutdown and reboot to AIY

This is for the original 2017 Google AIY Voice Kit software. Later versions don't use this file.

Update [action.py](aiyprojects-raspbian/src/action.py) on your Pi:

```
sudo nano ~/voice-recognizer-raspi/src/action.py
```

Restart the voice recogniser service:

```
sudo systemctl restart voice-recognizer.service
```

Then say "pi power off" or "pi reboot".

---
## Clear terminal history

To clear the history in this terminal and the saved history file:

```
history -c && history -w
```
