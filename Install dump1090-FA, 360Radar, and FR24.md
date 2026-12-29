# Install dump1090-fa, 360Radar, and FR24

How to feed FlightAware, 360Radar and Flightradar24 from one Raspberry Pi and one SDR dongle.

*Last checked against the FlightAware and Flightradar24 instructions: December 2026.*

Already set up? See [Update 360Radar, FR24 and dump1090](Update%20360radar%20feeder%20with%20dump1090-multability.md).

## Contents

1. [Before you start](#1-before-you-start)
2. [Install PiAware and dump1090-fa](#2-install-piaware-and-dump1090-fa)
3. [Set your location](#3-set-your-location)
4. [Install FR24](#4-install-fr24)
5. [Install 360Radar](#5-install-360radar)
6. [Check everything is working](#6-check-everything-is-working)
7. [Troubleshooting](#7-troubleshooting)

## How it fits together

Only one program can use the SDR dongle at a time. Here that is dump1090-fa, and the feeders read their data from it on port 30005 (Beast format).

```
SDR dongle --> dump1090-fa --> port 30005 --> PiAware   --> FlightAware
                                          --> fr24feed  --> Flightradar24
                                          --> 360Radar  --> 360Radar
```

Install dump1090-fa first, so the other feeders have something to connect to.

## 1. Before you start

You will need:

* A Raspberry Pi running Raspberry Pi OS Trixie, Bookworm or Bullseye, which are the versions [FlightAware supports](https://uk.flightaware.com/adsb/piaware/install)
* An RTL-SDR dongle and a 1090 MHz antenna
* Your antenna's latitude and longitude in decimal degrees, and its height

Check which version you have:

```
grep PRETTY_NAME /etc/os-release
```

Bring everything up to date and reboot:

```
sudo apt update
sudo apt full-upgrade
sudo reboot
```

## 2. Install PiAware and dump1090-fa

Add the FlightAware repository. Version 1.2 of this package is out of date, so use 1.3 or newer. The [FlightAware install page](https://uk.flightaware.com/adsb/piaware/install) always has the current link.

```
wget https://uk.flightaware.com/adsb/piaware/files/packages/pool/piaware/f/flightaware-apt-repository/flightaware-apt-repository_1.3_all.deb
sudo dpkg -i flightaware-apt-repository_1.3_all.deb
```

Install PiAware and dump1090-fa:

```
sudo apt update
sudo apt install piaware dump1090-fa
```

Optional: allow PiAware to update itself, and allow updates you ask for on the FlightAware website. Both are off by default.

```
sudo piaware-config allow-auto-updates yes
sudo piaware-config allow-manual-updates yes
```

Optional, U.S. only: 978 MHz UAT isn't used anywhere else, and it needs a second dongle.

```
sudo apt install dump978-fa
```

Reboot:

```
sudo reboot
```

Wait about five minutes, then link the Pi to your FlightAware account at [flightaware.com/adsb/piaware/claim](https://uk.flightaware.com/adsb/piaware/claim).

If the Pi isn't listed there, get its feeder ID:

```
cat /var/cache/piaware/feeder_id
```

and add it to the end of the address: `https://www.flightaware.com/adsb/piaware/claim/YOUR-FEEDER-ID`

**Reinstalling?** To keep your old FlightAware site and statistics, use your old feeder ID:

```
sudo piaware-config feeder-id YOUR-OLD-FEEDER-ID
sudo systemctl restart piaware
```

## 3. Set your location

MLAT works out an aircraft's position from the time its signal reaches several receivers, so each feeder needs your exact antenna position. Use the same coordinates everywhere.

For FlightAware, open your [statistics page](https://uk.flightaware.com/adsb/stats), click the gear icon, and set the location and antenna height. PiAware passes this location on to dump1090-fa.

To set it by hand instead:

```
sudo nano /etc/default/dump1090-fa
```

Fill in these two lines, using your own position:

```
RECEIVER_LAT=51.50000
RECEIVER_LON=-0.12000
```

Then restart dump1090-fa:

```
sudo systemctl restart dump1090-fa
```

## 4. Install FR24

Run the installer from [Flightradar24](https://www.flightradar24.com/share-your-data):

```
wget -qO- https://fr24.com/install.sh | sudo bash -s
```

If it stops with a signature error on Trixie, see [Troubleshooting](#fr24-signature-error-on-trixie).

It will ask for your email address, antenna position and some other details:

| Question | Answer |
| --- | --- |
| FR24 sharing key | Your existing key if you are reinstalling, otherwise leave it blank |
| Take part in MLAT | **no**, because you are also feeding other networks |
| Use autoconfig | **yes**, if it finds dump1090 |

If you have to set the receiver yourself, use:

| Setting | Value |
| --- | --- |
| Receiver type | ModeS Beast |
| Connection | Network (TCP) |
| Host | `127.0.0.1` |
| Port | `30005` |

Don't choose the DVB-T option. That makes fr24feed try to use the dongle itself, and dump1090-fa already has it.

Start it now and at every boot:

```
sudo systemctl enable fr24feed
sudo systemctl restart fr24feed
```

## 5. Install 360Radar

360Radar gives you a package for your own region, so its commands aren't copied here. Follow the [MLAT client instructions on Low Flying Wales](https://radar.lowflyingwales.co.uk/installing-the-mlat-client-on-a-raspberry-pi/).

When you do:

* **Skip any step that installs dump1090.** You already have dump1090-fa, and a second copy will fight over the dongle. Steps that edit `/etc/default/dump1090-mutability` don't apply either.
* **Use Beast input** from `127.0.0.1`, port `30005`.
* **Use the same latitude, longitude and height** as in step 3.
* **Check the package suits your version of Raspberry Pi OS.** MLAT clients are built for a particular version of Python, which you can check with `python3 --version`. If there isn't one for yours, ask 360Radar before installing an older one.

Make a note of the package name, as you will need it to update or remove it later:

```
dpkg -l | grep -Ei '360r|lfw|mlat'
```

## 6. Check everything is working

Check the services are running:

```
systemctl status dump1090-fa piaware fr24feed --no-pager
piaware-status
fr24feed-status
```

Check what is connected to dump1090-fa. Each feeder should show up on port 30005:

```
sudo ss -tnp | grep 30005
```

Look at the web pages, replacing `raspberrypi.local` if you changed your Pi's name:

| Page | Address |
| --- | --- |
| Live map (SkyAware) | `http://raspberrypi.local:8080/` |
| FR24 status and settings | `http://raspberrypi.local:8754/` |

## 7. Troubleshooting

### FR24 signature error on Trixie

Since 1 February 2026, Trixie rejects repository keys that rely on SHA1, which Flightradar24's original key did. The error includes:

```
SHA1 is not considered secure since 2026-02-01T00:00:00Z
```

Flightradar24 published a [replacement key](https://forum.flightradar24.com/forum/radar-forums/flightradar24-feeding-data-to-flightradar24/230581-fr24-repo-feed-signing-key-uses-sha1-trixie-will-stop-supporting-it-by-february). Download it and look at its fingerprints:

```
wget -O /tmp/fr24.pub https://repo-feed.flightradar24.com/flightradar24.2026.pub
gpg --show-keys --with-subkey-fingerprint /tmp/fr24.pub
```

One of them should be `ED843290A602413685E57D436F7703F65FA1BDAF`. If so, install the key:

```
sudo mkdir -p /etc/apt/keyrings
gpg --dearmor < /tmp/fr24.pub | sudo tee /etc/apt/keyrings/flightradar24.gpg > /dev/null
```

Make sure the repository uses that key:

```
echo "deb [signed-by=/etc/apt/keyrings/flightradar24.gpg] https://repo-feed.flightradar24.com flightradar24 raspberrypi-stable" | sudo tee /etc/apt/sources.list.d/fr24feed.list
```

Then finish the install:

```
sudo apt update
sudo apt install fr24feed
sudo fr24feed --signup
```

If apt says there are conflicting values for `Signed-By`, the repository is listed twice. Find the other file with the command below, and delete it:

```
grep -rl flightradar24 /etc/apt/sources.list /etc/apt/sources.list.d/
```

Some posts suggest adding `[trusted=yes]` instead. That turns off the signature check altogether, so it's best avoided.

### dump1090-fa won't start, or there are no aircraft

```
sudo journalctl -u dump1090-fa -n 50 --no-pager
```

If the dongle is busy, something else is using it. Look for another decoder:

```
ps aux | grep -Ei 'dump1090|readsb|rtl_' | grep -v grep
```

If that is dump1090-mutability, see [Move from dump1090-mutability](Update%20360radar%20feeder%20with%20dump1090-multability.md#move-from-dump1090-mutability-to-dump1090-fa).

If you have more than one dongle, put the serial number of the 1090 MHz one in `RECEIVER_SERIAL=` in `/etc/default/dump1090-fa`.

### MLAT isn't working

Check that your location is right everywhere, and that the Pi's clock is synchronised:

```
timedatectl
```

It should say `System clock synchronized: yes`.
