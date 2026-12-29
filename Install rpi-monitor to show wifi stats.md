# Install RPi-Monitor to show Wi-Fi stats

[RPi-Monitor](https://github.com/XavierBerger/RPi-Monitor) shows your Raspberry Pi's status and history on a web page. By default it shows Ethernet traffic, and this guide switches it to Wi-Fi.

*Last checked against the RPi-Monitor README: December 2026.*

RPi-Monitor now has its own install script. The older instructions used `apt-key`, which Trixie no longer includes.

## Remove an old version

Skip this if you have never installed RPi-Monitor.

The new script won't run while the old package is installed. Back up your settings, then remove the package and its repository:

```
sudo cp -a /etc/rpimonitor ~/rpimonitor-backup
sudo apt remove rpimonitor
sudo rm -f /etc/apt/sources.list.d/rpimonitor.list
sudo apt update
```

## Install or update

```
sudo apt install curl jq unzip
curl -fsSL https://raw.githubusercontent.com/RPi-Monitor/RPi-Monitor/main/install.sh | sudo bash
```

Run the second command again whenever you want to update. It keeps your settings.

Open `http://raspberrypi.local:8888/` to check that it works.

## Show Wi-Fi instead of Ethernet

RPi-Monitor comes with a Wi-Fi template, so you only need to turn it on:

```
sudo nano /etc/rpimonitor/data.conf
```

Add a `#` to the start of the network line, and remove the `#` from the wlan line:

```
#include=/etc/rpimonitor/template/network.conf
include=/etc/rpimonitor/template/wlan.conf
```

To show both, leave both lines without a `#`.

Restart RPi-Monitor:

```
sudo systemctl restart rpimonitord
```

If the figures stay at zero, check the name of your Wi-Fi connection:

```
ls /sys/class/net
```

If it isn't `wlan0`, change `wlan0` to match in `/etc/rpimonitor/template/wlan.conf` and restart again.
