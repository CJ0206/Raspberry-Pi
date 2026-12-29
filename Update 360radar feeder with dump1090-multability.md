# Update 360Radar, FR24 and dump1090

How to update your feeders, change your location, and move from dump1090-mutability to dump1090-fa.

*Last checked against the FlightAware and Flightradar24 instructions: December 2026.*

Starting from scratch? See [Install dump1090-fa, 360Radar, and FR24](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md).

> **dump1090-mutability is no longer maintained.** Its [author](https://github.com/mutability/dump1090) asks people not to use it for new installs, and recommends dump1090-fa instead.

## Contents

* [Which dump1090 do I have?](#which-dump1090-do-i-have)
* [Update PiAware, dump1090-fa and FR24](#update-piaware-dump1090-fa-and-fr24)
* [Update 360Radar](#update-360radar)
* [Change your location](#change-your-location)
* [Move from dump1090-mutability to dump1090-fa](#move-from-dump1090-mutability-to-dump1090-fa)
* [Customise the map](#customise-the-map)
* [Still using dump1090-mutability](#still-using-dump1090-mutability)

## Which dump1090 do I have?

```
dpkg -l | grep dump1090
```

## Update PiAware, dump1090-fa and FR24

These all update through apt:

```
sudo apt update
sudo apt full-upgrade
sudo reboot
```

If you set up FlightAware a while ago, check the version of its repository package:

```
dpkg -s flightaware-apt-repository | grep Version
```

If it is older than 1.3, [install the new one](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md#2-install-piaware-and-dump1090-fa) and then update again.

If FR24 gives a signature error on Trixie, [replace its key](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md#fr24-signature-error-on-trixie).

## Update 360Radar

**1. Find the name of your current package:**

```
dpkg -l | grep -Ei '360r|lfw'
```

The examples below use `360r-mlat-test-svr2`. Replace it with your own.

**2. Back up your settings**, so you have your name and coordinates to hand:

```
sudo cp /etc/default/360r-mlat-test-svr2 ~/360radar-backup.txt
```

**3. Remove the old feeder.** `purge` stops it and removes its settings too, so the new one starts clean:

```
sudo apt purge 360r-mlat-test-svr2
```

If a settings file is still there afterwards, delete it:

```
sudo rm -f /etc/default/360r-mlat-test-svr2
```

**4. Install the new feeder** using the [instructions on Low Flying Wales](https://radar.lowflyingwales.co.uk/installing-the-mlat-client-on-a-raspberry-pi/). Skip any step that installs dump1090, and see the [notes on using it with dump1090-fa](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md#5-install-360radar).

**5. Check it is running**, using the new package's name:

```
sudo systemctl status 360r-mlat-test-svr2 --no-pager
tail /var/log/360r-mlat-test-svr2.log
```

> **Upgraded Raspberry Pi OS?** A feeder built for the old version of Python can stop working after a major upgrade, such as Bookworm to Trixie. If 360Radar stopped after an upgrade, you need a new package.

## Change your location

If you move the antenna, change the location in every feeder, or MLAT won't work properly.

| Feeder | Where to change it |
| --- | --- |
| FlightAware and dump1090-fa | Gear icon on your [statistics page](https://uk.flightaware.com/adsb/stats) |
| dump1090-fa, if set by hand | `RECEIVER_LAT` and `RECEIVER_LON` in `/etc/default/dump1090-fa` |
| FR24 | `sudo fr24feed --signup`, using your existing sharing key |
| 360Radar | Its file in `/etc/default/`, or purge and reinstall as above |

Restart whatever you changed:

```
sudo systemctl restart dump1090-fa
sudo systemctl restart fr24feed
sudo systemctl restart 360r-mlat-test-svr2
```

Other FR24 settings are at `http://raspberrypi.local:8754/`.

## Move from dump1090-mutability to dump1090-fa

**1. Back up your settings:**

```
cp /etc/default/dump1090-mutability ~/dump1090-mutability-backup.txt
cp /usr/share/dump1090-mutability/html/config.js ~/config-backup.js
```

**2. Remove dump1090-mutability.** It has to let go of the dongle before dump1090-fa can use it:

```
sudo systemctl stop dump1090-mutability
sudo apt purge dump1090-mutability
```

**3. Install dump1090-fa** by following [step 2 of the install guide](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md#2-install-piaware-and-dump1090-fa), then set your location in step 3.

**4. Point the feeders at it.** dump1090-fa sends Beast data on port 30005. dump1090-mutability normally uses the same port, so 360Radar and FR24 may just carry on working. Check that each one uses `127.0.0.1` and `30005`, not the dongle.

**5. Reboot and check:**

```
sudo reboot
```

Then go through the [checks in the install guide](Install%20dump1090-FA,%20360Radar,%20and%20FR24.md#6-check-everything-is-working).

The map also moves, from `/dump1090/` to `http://raspberrypi.local:8080/`.

## Customise the map

For dump1090-fa:

```
sudo cp /usr/share/skyaware/html/config.js ~/skyaware-config-original.js
sudo nano /usr/share/skyaware/html/config.js
```

Some useful settings, with example values:

```
DisplayUnits = "nautical";            // or "metric" or "imperial"
PageName = "My Radar";

SiteCircles = true;                   // range rings
DefaultSiteCirclesCount = 5;          // how many
DefaultSiteCirclesBaseDistance = 20;  // distance to the first
DefaultSiteCirclesInterval = 20;      // gap between the rest
```

Reload the page to see your changes. Updating dump1090-fa replaces this file, so keep a copy.

Don't copy a dump1090-mutability `config.js` over this one, because the settings have different names.

## Still using dump1090-mutability

Change its settings, including your location:

```
sudo dpkg-reconfigure dump1090-mutability
```

Or edit the file directly, then restart it:

```
sudo nano /etc/default/dump1090-mutability
sudo systemctl restart dump1090-mutability
```

Edit the map, including the location and range rings:

```
sudo nano /usr/share/dump1090-mutability/html/config.js
```

[My file is here](/usr/share/dump1090-mutability/html/config.js). I've replaced my location with an example, so put yours in `SiteLat` and `SiteLon`.
