# VFIG wind tunnel installation and commissioning

This guide starts with a blank microSD card and ends with the Logitech C920
showing live video and mock instrument readings fullscreen on the Pi’s HDMI
display. The Pi needs internet access during setup so it can install its
software. Normal operation works without a network or keyboard.

## Setup connections

[![Setup connections. The laptop uses the local network for SSH and file transfer. The C920 USB lead plugs into a Raspberry Pi USB port. An HDMI cable connects the Pi’s HDMI output to the display’s HDMI input.](puml/setup-connections.svg)](puml/setup-connections.svg)

<details>

<summary>PlantUML source</summary>

```plantuml
@startuml puml/setup-connections.svg
left to right direction
skinparam shadowing false
skinparam backgroundColor #FFFFFF
skinparam defaultFontName SansSerif
skinparam defaultFontSize 14
skinparam ArrowColor #334155
skinparam ArrowThickness 2
skinparam componentStyle rectangle
skinparam component {
  BackgroundColor #F8FAFC
  BorderColor #475569
  FontColor #0F172A
}

component "Laptop" as laptop
component "Raspberry Pi" as pi #E0F2FE {
  portin "<back:#FFFFFF>Network</back>" as pi_network
  portout "<back:#FFFFFF>USB port</back>" as pi_usb
  portout "<back:#FFFFFF>HDMI out</back>" as pi_hdmi
}
component "Logitech C920 webcam" as camera {
  portin "<back:#FFFFFF>USB lead</back>" as camera_usb
}
component "HDMI display" as display {
  portin "<back:#FFFFFF>HDMI in</back>" as display_hdmi
}

laptop ..> pi_network : Local network\nSSH and file transfer
pi_usb -- camera_usb : USB cable
pi_hdmi -- display_hdmi : HDMI cable
@enduml
```

</details>

Connect the laptop and Pi to the same local network using Wi-Fi or Ethernet.
Follow the solid cable lines between the labeled ports. Use a USB port
directly on the Pi for the webcam.

## Before you go to the lab

- Bring the Raspberry Pi and its power supply, a microSD card you can erase,
  and a computer with a microSD card reader.
- Bring the mounted C920, an HDMI display and its cable, and a USB keyboard
  and mouse for setup and troubleshooting.
- Download [Raspberry Pi Imager](https://www.raspberrypi.com/software/) and
  save [wind-tunnel-pi.zip](wind-tunnel-pi.zip) to your computer. Keep the ZIP
  intact for transfer to the Pi.
- Arrange a lab network with internet access that both your computer and the
  Pi can join. Use Wi-Fi or connect the Pi to the network by Ethernet.
- Leave the sensors, fans, smoke machine, laser, and switched accessories
  disconnected for this first test.

## 1. Image the microSD card

1. Put the microSD card in your computer and open Raspberry Pi Imager.
2. Select your exact Raspberry Pi model. For the operating system, select
   standard **Raspberry Pi OS (64-bit)** with the Raspberry Pi Desktop
   (Debian Trixie). For a Pi that only supports 32-bit, select the standard
   32-bit desktop version. The Lite image lacks the desktop used by the
   kiosk. [Raspberry Pi OS images](https://www.raspberrypi.com/software/operating-systems/)
3. Select the microSD card as the storage device. Double-check its name and
   capacity before writing. This erases the selected drive.
4. In **Customisation**, set the following:

   | Setting | What to enter |
   | --- | --- |
   | Hostname | `vfig-tunnel` for one Pi, or a unique name for each Pi if several share the network |
   | Localisation | Your time zone and keyboard layout |
   | User | A username such as `tunnel` and a password you can retrieve at the lab |
   | Wi-Fi | Your lab network name and password, or skip this if the Pi will use Ethernet |
   | Remote access | Enable SSH and select password authentication |

5. Write the card, wait for Imager to finish verifying it, and eject it.
   [Raspberry Pi Imager instructions](https://www.raspberrypi.com/documentation/computers/imager.html#customise-your-operating-system)

The commands below use the sample username `tunnel` and hostname
`vfig-tunnel`. Substitute your own values wherever they differ.

## 2. Boot the Pi and connect over SSH

1. With the Pi unplugged, insert the microSD card. Plug the C920 directly
   into the Pi, connect HDMI, keyboard, and mouse, and connect Ethernet if
   you chose wired networking.
2. Turn on the HDMI display, select its HDMI input, and power on the Pi.
   Wait for the Raspberry Pi desktop. First boot can take a few minutes.
3. On your **computer**, open **Git Bash** and run:

   ```bash
   ssh tunnel@vfig-tunnel.local
   ```

   On the first connection, confirm the host prompt for the Pi you just
   set up, then enter the password from Imager. SSH does not echo password
   characters as you type. The terminal is now running commands **on the Pi**.
   [Raspberry Pi SSH instructions](https://www.raspberrypi.com/documentation/computers/remote-access.html#connect-to-an-ssh-server)

4. Run these checks **in the SSH session**. The first two commands should
   report the hostname and user you set. Look for `trixie` in the OS information.

   ```bash
   hostname
   whoami
   cat /etc/os-release
   ```

If `vfig-tunnel.local` does not resolve, open Terminal on the **Pi desktop**
and run `hostname -I`. Use the Pi’s local IP address in place of
`vfig-tunnel.local` in the SSH and copy commands. If the connection still
times out, check that both devices are on the same network. Some guest
networks keep connected devices from reaching one another.

## 3. Copy and install the wind-tunnel software

On your **computer**, open a **second Git Bash window**. Go to the folder
where you saved the bundle. These commands assume you saved it in Downloads.

```bash
cd "$HOME/Downloads"
scp wind-tunnel-pi.zip tunnel@vfig-tunnel.local:
```

The trailing colon tells `scp` to put the ZIP in the Pi user’s home folder.
Enter the Pi password again if asked.

Back in the **SSH session**, run the following on a fresh installation. If
`~/wind-tunnel` already exists, back it up before extracting so you keep any
custom settings and recordings.

```bash
cd "$HOME"
python3 -m zipfile -t wind-tunnel-pi.zip &&
    python3 -m zipfile -e wind-tunnel-pi.zip "$HOME" &&
    cd "$HOME/wind-tunnel" &&
    bash install-kiosk.sh
```

The installer downloads packages, enables desktop autologin, disables
screen blanking, and registers the fullscreen launcher. Run it as the
normal Pi user you created in Imager. It invokes `sudo` for the steps
that need it. When you see **Wind Tunnel will start fullscreen at the next
boot**, run:

```bash
sudo reboot
```

SSH disconnects during reboot. Watch the Pi’s HDMI screen. It should briefly
show the desktop and then open the fullscreen camera view with **MOCK SENSORS**
in the instrument panel.

## 4. Commission the camera and controls

1. Move your hand in front of the C920 to confirm the image is live. With the
   upside-down mount and a fresh user profile, the image should be upright.
   Hold printed text in view to check that it reads normally.
2. With the keyboard still attached, press **V** twice to test rotation and
   return to the upright image. Press **H** twice to test and reset mirroring.
   Each change should produce an on-screen message.
3. If the two physical camera buttons are available, shut down the Pi with
   `sudo poweroff` from SSH or the Pi desktop Terminal. Once it has shut down,
   disconnect power before wiring. Use normally open momentary buttons.

   | Function | BCM GPIO | Physical signal pin | Physical ground pin |
   | --- | ---: | ---: | ---: |
   | Rotate image 180° | 5 | 29 | 30 |
   | Mirror left/right | 6 | 31 | 30 |

   Both buttons can share ground. The app enables the internal pull-ups.
   [Raspberry Pi GPIO header reference](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio)

4. Power up and test both buttons. Change one setting, reboot, and confirm
   the setting persisted. Restore the intended final view.
5. Verify a cold offline boot. On the Pi, press **Q** to return to the desktop.
   Turn Wi-Fi off from the desktop network menu and unplug Ethernet if
   connected. Open Terminal on the Pi and run `sudo poweroff`. After shutdown,
   disconnect power and unplug the keyboard and mouse. Reconnect power and
   verify that the live camera and mock readings still open fullscreen on
   their own.

For a recording check while the keyboard is connected, press **R** to
start a short recording and **R** again to stop. Each run is saved in a
timestamped folder under `~/wind-tunnel/runs/` with sensor CSV, run
settings, and video when enabled.

## 5. Run manually or troubleshoot

**Open the monitor from the Pi desktop.** Press **Q** if the kiosk is
running. Open Terminal **on the Pi desktop** and run:

```bash
cd "$HOME/wind-tunnel"
python3 monitor.py --mock-sensors --windowed
```

Omit `--windowed` for fullscreen. Add `--camera-buttons` to include the
GPIO buttons in a manual run. To check the display without the webcam,
use `python3 monitor.py --demo --windowed`.

**The desktop opens but the kiosk does not.** Check the startup log from
SSH or the Pi desktop Terminal:

```bash
tail -n 60 "$HOME/.local/state/wind-tunnel/kiosk.log"
```

If the log is missing, check that you installed as the same user who signs
in to the desktop and that the installer finished successfully.

**The monitor says “Waiting for camera.”** Check that the C920 is connected
directly to a Pi USB port. From SSH or the Pi desktop Terminal, list the cameras:

```bash
v4l2-ctl --list-devices
ls -l /dev/v4l/by-id/
```

If the Pi lists more than one camera, test the C920 capture path from the
Pi desktop Terminal using `--camera` followed by its exact path from the list.
Prefer the C920 entry ending in `-video-index0` if present. Once it works,
add a `camera_device` entry with that path to `~/wind-tunnel/config.json`
so the kiosk uses it on the next boot.

## Optional COLBOR connection check

After the camera passes the offline test, you can check whether the COLBOR
CF3 V2 or its remote appears over Bluetooth. Reconnect the Pi to the network
to install the optional package once. Run the guided capture from SSH or
the Pi desktop Terminal:

```bash
sudo apt install python3-bleak
cd "$HOME/wind-tunnel"
python3 -m tools.test_colbor --guided --output colbor-capture.jsonl
```

Follow the three prompts. Use a remote action that does not start fog. The
capture is saved as `~/wind-tunnel/colbor-capture.jsonl` on the Pi. To retrieve
it, run the following on your **computer** in Git Bash while both devices
are on the same network:

```bash
cd "$HOME/Downloads"
scp tunnel@vfig-tunnel.local:wind-tunnel/colbor-capture.jsonl .
```

See the [equipment and bench diagnostics](README.md#equipment-controls-and-bench-diagnostics)
for AP2 and USB power tests and the optional COLBOR connection probe.
