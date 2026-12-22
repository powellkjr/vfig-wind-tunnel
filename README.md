# Raspberry Pi wind tunnel instrumentation

The [modular sensor section](<cad/Modulare Sensor/README.md>) contains the editable Fusion master, print meshes, twelve-tap survey map, junction pressure pickup, design decisions and first-print instructions. It builds on the instrumentation and calibration approach documented below.

Build the two velocity channels first. Use a temporary manometer to measure static suction with both fan setups, then add the third sensor for the full display. Commission the system with clean air before qualifying the pressure plumbing for your visualization fluid.

## Geometry and placement

| Station | Clear width × height | Open area | Source |
| --- | ---: | ---: | --- |
| P1, upstream constant-area duct | 204.8 × 204.8 mm | 41,921.58 mm² | Large Duct Section STEP, corroborated by Basic Duct Section STL |
| P2, downstream constant-area duct | 102.4 × 102.4 mm | 10,464.30 mm² | Small Duct Section STEP, corroborated by both openings of the attached Test Section Frame STL |

Areas use the rounded inner contours from the reference STEP files. The attached frame is 175 mm long with 125.6 mm-wide external end flanges. Its center slice is open between the four posts, so measure the assembled floor and walls if you use a nonstandard chamber insert. The exact cone mesh was absent from the STL pack examined. The neighboring components and the author’s documented 4:1 contraction establish the baseline interface dimensions. Physically confirm the cone joints on your build before printing full parts. [MakerWorld model](https://makerworld.com/en/models/980796) · [Author’s AIAA paper](https://jerrod.hofferth.net/stemtunnel/Hofferth-STEM_Tunnel_Paper_2025.pdf) · [Author’s remixable interface files](https://www.printables.com/model/1150169)

```text
Flow →
Inlet → straightener/screens → smoke-rake section → P1 duct → contraction
      → P2 instrument duct (P2 and removable Pt) → clear chamber/model
      → diffuser → suction and exhaust

Outdoor    Powered 8-inch inline fan; AP2 out of the flow path
Indoor     Unpowered 8-inch inline fan remains installed; AP2 supplies suction
```

The P1 duct can replace an empty large duct if it puts P1 after the last screen or rake and adjacent to the contraction. The P2 duct adds 75 mm ahead of the clear chamber. Retain the final inlet hardware, seals, exhaust routing and model mount during calibration. Keep the analyzer and buttons electrically independent of both fans.

## Pressure and range

Use (r = A_2/A_1 = 0.24962), so (1-r^2 = 0.93769). The monitor computes the ideal contraction speed from `sqrt(2 × DP1 / (rho × (1-r²)))` and applies a fitted per-mode multiplier when available. The contraction supplies an estimate of the area-mean speed after calibration. The pitot speed from `sqrt(2 × DP2 / rho)` is a local reading at the tip. The static gauge channel reports `P2 − Pa` with its sign intact.

| Speed | Ideal DP1 | Pitot DP2 |
| ---: | ---: | ---: |
| 2 m/s | 2.25 Pa | 2.40 Pa |
| 4 m/s | 9.00 Pa | 9.60 Pa |
| 10 m/s | 56.26 Pa | 60.00 Pa |
| 15 m/s | 126.59 Pa | 135.00 Pa |
| 20 m/s | 225.05 Pa | 240.00 Pa |
| 25 m/s | 351.63 Pa | 375.00 Pa |

Table assumes 1.20 kg/m³ and neglects loss. xTool lists 150 m³/h for the AP2. If that flow passes through the test section, the mean speed is about 4 m/s. Use 2–4 m/s as an indoor commissioning scenario and 10–20 m/s as an outdoor sizing scenario. The author measured approximately 15 m/s on the documented 8-inch upgrade. Your operating points depend on the fan model, diffuser, filter loading, idle fan resistance and exhaust routing. Static gauge pressure depends on those losses and may be several times the pitot reading. xTool discusses 1,500 Pa resistance in its FAQ, so measure P2 against ambient separately. [AP2 manual](https://support.xtool.com/article/1647) · [AP2 FAQ](https://support.xtool.com/article/1728) · [Author’s measurements](https://jerrod.hofferth.net/stemtunnel/Hofferth-STEM_Tunnel_Paper_2025.pdf)

| Channel | Positive port | Negative port | Baseline sensor |
| --- | --- | --- | --- |
| DP1, contraction | P1 static manifold | P2 static manifold | SDP810-500Pa, MUX CH0 |
| DP2, pitot | Pt probe | P2 static manifold | SDP810-500Pa, MUX CH1 |
| DP3, static gauge | P2 static manifold | Shielded ambient | DLHR-L05D-E1BD-C-NAV8, MUX CH2, subject to manometer check |

Two simultaneous sensors are enough for calibration. An inexpensive water U-tube can cover DP3 during commissioning. Use a rigid board with about 300 mm of vertical level-difference range and a catch bottle between the tube and tunnel. Read the difference between liquid levels, with 1 mm of water approximately 9.81 Pa. Run from low to high in both configurations. Fit the L05D if peak absolute suction stays under 1,000 Pa. Fit the L10D, rated ±2,491 Pa, if measured peaks exceed 1,000 Pa and stay below about 2,000 Pa. Update `range_pa` in the config to 2490.9 for the L10D. If either velocity channel approaches 400 Pa, check span headroom and select a higher-range sensor before accepting those runs. [DLHR datasheet](https://www.allsensors.com/hubfs/Product-Data-Sheets/DS-0350.pdf)

| Candidate | Trade-off |
| --- | --- |
| SDP810-500Pa | ±500 Pa, 0.1 Pa zero-point accuracy and 3% of reading span accuracy. Covers pitot speeds to about 28.9 m/s at the assumed density. Good starting point for dry DP1/DP2. |
| SDP810-125Pa | About 0.08 Pa zero-point accuracy and the same stated span accuracy. About 14.4 m/s pitot ceiling, which places it below the author’s outdoor result. Consider it only for a separately ranged low-speed channel if measurements justify it. |
| DLHR-L02D diaphragm | Approximately ±500 Pa with no intentional through-flow between the pressure references. The datasheet’s maximum total error band is ±0.75% of its stated 500 Pa full-scale definition, about ±3.75 Pa. That is consequential at a 2–10 Pa indoor signal. Tare and characterize it at the actual low-pressure points before choosing it for DP1/DP2. The F50D is a ±125 Pa version with a maximum band of about ±1.9 Pa. |
| Honeywell ABP2 liquid-media variants | Media protection and pressure range depend on the order code and port. Consider for gauge duty if the manufacturer confirms compatibility for the exposed port, differential range and actual fluid. |

[Sensirion digital SDP810 datasheet](https://sensirion.com/media/documents/90500156/6167E43B/Sensirion_Differential_Pressure_Datasheet_SDP8xx_Digital.pdf) · [Amphenol All Sensors DLHR datasheet](https://www.allsensors.com/hubfs/Product-Data-Sheets/DS-0350.pdf) · [Honeywell ABP2 series](https://automation.honeywell.com/it/it/products/sensing-solutions/sensors/pressure-sensors/board-mount-pressure-amplified/basic-abp2-series-board-mount-pressure-sensor)

The SDP810 moves a small volume of air through the instrument. Fit short, generously sized lines, and measure the error with the whole assembly because tubing, traps or membranes can change its gain and response. The low-range DLHRs also specify dry media. Locate electronics above the dry ends of the tubes, with drainable vertical traps at low points where liquid could collect. Traps catch droplets. Confirm any membrane and aerosol compatibility for the exact fog fluid, then compare zero, span and step response before and after a short visualization run. Until qualified, cap the tunnel-side instrument lines for fog-only runs and disable the corresponding sensor channels in a separate config by removing those entries. Removing the pitot and installing the blank also avoids disturbing the smoke streaks. Verify the intended fluid against the AP2 and fluid manufacturers’ instructions before indoor use. [Sensirion pressure engineering guide](https://sensirion.com/media/documents/C3059EE6/667E9FD4/DP_AN_Engineering_Guide_V1.0.pdf) · [AP2 manual](https://support.xtool.com/article/1647)

## CAD and fabrication

The [CAD directory](cad/) contains five paired STEP and STL designs for Fusion and the slicer, respectively.

| Part | Quantity | Features |
| --- | ---: | --- |
| `P1-static-duct` | 1 | 75 mm large duct with four flush Ø1 mm taps at the 37.5 mm station. |
| `P2-instrument-duct` | 1 | 75 mm small duct with four equivalent static taps, a top probe socket and three blind M3 insert holes. |
| `probe-blank` | 1 | Flush plug, shaped for a 0.5 mm compressed gasket. |
| `pitot-25mm` | 1 | Tip 25 mm below the inner roof, or 24.4% of bore height. |
| `pitot-51mm` | 1 | Tip 51.2 mm below the roof at geometric center. |

1. Inspect both ends of each STEP in Fusion against the actual cone and chamber. The source STEP end geometry is preserved. If you want an inexpensive fit check, use a slicer cut to print only the first and last 10 mm of each duct and try the existing junction rings and seals. For a complete print, align the shaft of the duct, CAD Y, with the slicer Z axis and orient the simpler solid flange on the bed. Check supports around the exterior bosses and the P2 pad. Allow at least 228 × 228 mm plus brim for P1. Use a smooth bore finish and start with four to five wall perimeters.
2. For each static port, clear the Ø1 mm passage by hand and deburr it without chamfering the bore face. The outer Ø4.2 mm pilot is 5 mm deep for a hand-tapped M5×0.8 barb. Pick fittings with thread engagement within the 5 mm depth and seal them without obstructing the small passage. Route the four branches at each station to a common node with closely matched hose lengths. Use the three-way P2 fanout at the manifold to feed all three sensors.
3. Fit the three M3 heat-set inserts into the P2 pad. Select short inserts with the recommended 4.2 mm pilot and at most 4 mm installed length, and trial the fit on scrap. The gasket goes around the plug, outside the flow. Punch a center clearance and screw holes in thin closed-cell silicone and check the plug is flush when tightened. The asymmetric screw pattern sets the orientation. Install the duct with the keyed probe mouth pointing toward the contraction. In CAD, flow is along +Y, the pick-up opening is at Y = 37.5 mm beside the static station, and the stem is aft at Y = 53 mm.
4. Print the probe so both ends of the 2 mm pressure channel can be cleared. Inspect the slicer preview for bridging and keep supports out of the two openings. Clear the straight bores from the upstream mouth and the top hose stub with a depth stop, leaving the closed elbow floor intact. Slip 3 mm ID flexible tubing over the 4 mm stub and retain it externally. Seal printed porosity from the outside only. Check continuity end-to-end and leak-check each probe with the mouth temporarily capped.
5. Put the boards and manifold next to the tunnel on a stand or rail, using a vented enclosure with strain relief and a removable lid. Keep the gauge reference end in sheltered ambient air, away from the fan exhaust. Run the BME280 to shaded clean inlet air, away from Pi heat and the direct jet. Put the C920 on an adjustable mount facing the clear chamber and use a baffled LED at an angle to avoid window glare.

`build_cad.py` regenerates the parts using FreeCAD’s Python and the original reference STEP folder as its first argument. Source CAD by Jerrod Hofferth. The machining features and probe assemblies are added by the script.

## Bill of materials and wiring

| Qty | Item | Notes |
| ---: | --- | --- |
| 2 | Sensirion SDP810-500Pa | DP1 and DP2. About US$33 each in the cited catalog. |
| 1 | Amphenol DLHR-L05D-E1BD-C-NAV8 | DP3, pending the manometer check. Allow US$65–85 for planning. |
| 1 each | TCA9548A breakout, BME280 breakout | Use boards with 3.3 V I²C pull-ups and confirm the BME280 address. |
| 1 | Small perfboard, headers and enclosure | Include 100 nF ceramic decoupling at each bare sensor, power/ground distribution, standoffs and cable strain relief. |
| 8 | M5×0.8 barbs | Pick 5 mm or shorter threads and seal with compatible O-rings or sealant. |
| 2 + 1 | Four-input static manifolds and a one-to-three splitter | Alternatively, eight small tees total. Include caps and rigid or barbed reducers where tubing sizes differ. |
| 2–3 m | Flexible pressure tubing | Size individually for the fittings. Start with 3 mm ID at the probe and SDP810. The DLHR barbs are smaller. Add tubing clips and labels. |
| 3 each | M3 heat-set inserts and screws | M3 × 8 mm screw starting point with a 4 mm plate. Trial fit. Include gasket sheet and flange seals. |
| 1 each as needed | Large and small junction ring sets, supports, filament | Reuse a ring where the P1 replaces a duct. Add a small ring at the new P2 joint. Print a fit section first. |
| 1 | U-tube setup or borrowed differential manometer | Include transparent tube, vertical ruler and catch bottle if water-based. |
| 4 optional | Normally open panel buttons | Zero, Record, Display and Freeze. Mode and probe toggle can use two additional buttons. |
| Reuse | Pi with rated PSU and storage, C920, HDMI monitor, duct fan, AP2 | Include USB/HDMI cables, camera mount and an LED light if needed. |

Allow roughly **US$110–150** for the first two digital channels, plumbing and printed hardware if you reuse the listed equipment. Add roughly **US$65–85** for DP3. These are planning allowances before shipping and tax. [SDP810 distributor listing](https://www.mouser.com/en/c/semiconductors/sensor-ics/?m=Sensirion&tradename=Sensirion) · [DLHR-L05D distributor listing](https://www.newark.com/amphenol-all-sensors/dlhr-l05d-e1bd-c-nav8/pressure-sensor-diff-5inch-h2o/dp/37AJ8061)

```text
Pi 40-pin header              TCA9548A breakout (0x70)          Sensors
pin  1  3V3 ──────────────── VCC ──────────────────────────── all sensor VDD/Vs
pin  6  GND ──────────────── GND ──────────────────────────── all sensor GND
pin  3  GPIO2 / SDA ──────── SDA ── CH0 SD0 ───────────────── DP1 SDA
pin  5  GPIO3 / SCL ──────── SCL ── CH0 SC0 ───────────────── DP1 SCL
                                    CH1 SD1/SC1 ───────────── DP2 SDA/SCL
                                    CH2 SD2/SC2 ───────────── DP3 SDA/SCL
Pi SDA/SCL upstream of multiplexer ────────────────────────── BME280 (0x76)
```

Set TCA9548A A0/A1/A2 low and keep RESET high with the breakout pull-up. Provide SDA and SCL pull-ups to 3.3 V on each selected downstream segment if the board omits them. A starting value is 4.7 kΩ per line, subject to existing pull-ups and bus capacitance. Both SDP810s use `0x25`; the program selects one mux channel at a time. Bare SDP810 pin numbers are 1 SCL, 2 3.3 V, 3 GND and 4 SDA using the datasheet’s bottom view. For DLHR E1BD use pins 1 GND, 2 3.3 V, 3 SDA and 4 SCL. Hold pin 8 /SS high for I²C. Pins 5 EOC, 6 MISO and 7 NC remain open. On this sensor Port B is positive, so connect B to P2 and A to ambient. On the BME280 confirm I²C mode and update the address to `0x77` if required by its strap. [TI switch datasheet](https://www.ti.com/lit/ds/symlink/tca9548a.pdf) · [Raspberry Pi pinout](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio) · [Sensirion pinout](https://sensirion.com/media/documents/90500156/6167E43B/Sensirion_Differential_Pressure_Datasheet_SDP8xx_Digital.pdf#page=4) · [DLHR pinout](https://www.allsensors.com/hubfs/Product-Data-Sheets/DS-0350.pdf) · [Bosch BME280 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf)

Each optional momentary switch connects its GPIO to GND. To use four buttons, set `"buttons": {"zero": 17, "record": 27, "display": 22, "freeze": 23}` in `config.json`. These are BCM GPIO numbers and map in order to header pins 11, 13, 15 and 16. To select mode and probe state without a keyboard, add `"mode": 24` and `"probe": 25` for buttons at pins 18 and 22. These settings label measurements on screen and in the CSV. Fan power and physical probe installation remain manual.

## Running the monitor

### Webcam and mock readings

In Raspberry Pi Imager, select your Pi model and **Raspberry Pi OS (64-bit)** with the desktop (Debian Trixie). For an older 32-bit-only Pi, choose **Raspberry Pi OS (32-bit)** with the desktop. Set your local username and password in Imager. [Raspberry Pi OS images](https://www.raspberrypi.com/software/operating-systems/) · [Imager instructions](https://www.raspberrypi.com/documentation/computers/imager.html)

Copy `monitor.py`, `pressure.py` and `config.json` into `~/wind-tunnel` on the Pi. With the C920 plugged into USB and the monitor plugged into HDMI, open a terminal on the Pi desktop.

```bash
sudo apt update
sudo apt install python3-opencv python3-numpy v4l-utils
cd "$HOME/wind-tunnel"
python3 monitor.py --mock-sensors --windowed
```

The top shows the live camera. The bottom reserves space for contraction and pitot airspeeds, three pressure readings, and air temperature. It also shows the run number and recording status. The screen and video overlay show **MOCK SENSORS**. Use **M** to switch between indoor and outdoor readings, **P** to toggle the simulated pitot, **D** for compact or detailed layout, **F** to freeze the display, **R** to record, and **Q** to quit. Remove `--windowed` for fullscreen. Run `python3 monitor.py --demo --windowed` for the same layout with a webcam placeholder.

If the app is waiting for the camera, run `v4l2-ctl --list-devices`, locate the C920’s capture device, and relaunch with an explicit `--camera /dev/video0`, substituting the reported path. A stable path under `/dev/v4l/by-id/` also works. After setup, the camera and mock readings work offline.

### Fullscreen at boot and camera buttons

Use Raspberry Pi OS Desktop with the standard labwc session. Extract the latest Pi bundle into your home folder and run the installer once as your normal Pi user. It installs the GPIO support, enables desktop autologin, disables screen blanking and adds one launcher to the labwc autostart file. Then reboot. [Raspberry Pi kiosk documentation](https://www.raspberrypi.com/tutorials/how-to-use-a-raspberry-pi-in-kiosk-mode/)

```bash
cd "$HOME/wind-tunnel"
bash install-kiosk.sh
sudo reboot
```

With the Pi powered off, wire two normally open momentary buttons to the 40-pin header. Both can share ground on physical pin 30. The app provides the GPIO pull-ups.

| Button | BCM GPIO | Physical signal pin | Ground pin |
| --- | ---: | ---: | ---: |
| Rotate image 180° | 5 | 29 | 30 |
| Mirror left/right | 6 | 31 | 30 |

The first boot uses a 180° rotation and mirror off. Each press toggles one setting and saves it to the current user’s config. An on-screen message confirms the change. For maintenance with a keyboard, **V** rotates, **H** mirrors and **Q** exits to the desktop. You can override the camera used at boot by adding `"camera_device": "/dev/v4l/by-id/…-video-index0"` to `config.json`. The launch log is at `~/.local/state/wind-tunnel/kiosk.log` with the default XDG state location. If you manually added a prior Wind Tunnel launch command to the labwc startup file, remove that line so a single app instance opens. [Raspberry Pi GPIO pinout](https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008341-DS-1-Raspberry-Pi-4-datasheet.pdf#page=10)

### Equipment controls and bench diagnostics

Complete the first C920 kiosk boot and physical camera button test before attaching
any controlled loads. The kiosk launcher continues to use mock sensors. Equipment
controls are available for an interactive session. On a desktop with OpenCV and NumPy:

```bash
python monitor.py --demo --windowed --equipment simulate
```

The simulated AP2 changes the indoor mock readings, and the simulated laser and
LED can be switched independently. The buttons accept a mouse or a touch display
that supplies pointer events. Keyboard and GPIO camera controls remain available.

#### AP2 V2 Bluetooth

On the Pi, install the optional diagnostics and run them from the extracted
`~/wind-tunnel` folder:

```bash
sudo apt install python3-bleak uhubctl
cd "$HOME/wind-tunnel"
python3 -m tools.scan_ble
```

Scan with the AP2 in pairing mode and compare the results with the AP2 powered
off. The AP2 can appear unnamed. With the inline fan physically switched off,
substitute the AP2's address and start by reading its status:

```bash
AP2_ADDRESS='AA:BB:CC:DD:EE:FF'
python3 -m tools.test_ap2 "$AP2_ADDRESS"
python3 -m tools.test_ap2 "$AP2_ADDRESS" --gear 1 --inline-fan-off
python3 -m tools.test_ap2 "$AP2_ADDRESS" --gear 0
```

Use `--pair` once on the read-only diagnostic while the AP2 is in pairing mode
if commissioning a bond for reconnect. Confirm that status returns after a Pi
reboot and AP2 power cycle. If it stops advertising, use the unit's pairing
mode and check the existing bond before requesting another one. The app
reconnects by address and resumes status polling. Use the AP2 front panel
if BLE is unavailable. Fan gear and filter life come from device reports.
Verify actual airflow independently. The current adapter targets AP2 V2.
[AP2 V2 protocol and bonding notes](https://git.rambossek.at/PUBLIC/esphome-xtool-ap2/src/commit/878f7c9c27b6b0f44b2c152ccd005497c40ae998/SPEC.md)

#### Independent USB power

Connect the C920 directly to the Pi. With the laser disconnected, use
`uhubctl` to identify a dedicated external hub and record its location and
VID:PID. Use the upstream hub-specific permission setup so the kiosk user can
run the command without sudo. This adapter targets one exact hub connection.
Use a USB 2 connection when testing a dual-bus hub so the companion bus cannot
keep the port powered. The upstream compatibility list includes the RSH-A104
in USB 2 mode, the RSH-A10 and the UUGear MEGA4 for the Pi 4B. Verify the exact
unit and revision on the bench. [uhubctl compatibility and permissions](https://github.com/mvp/uhubctl)

```bash
uhubctl
HUB_LOCATION='1-1.3'
HUB_ID='2109:2822'
python3 -m tools.test_usb_power "$HUB_LOCATION" "$HUB_ID" 1 status
python3 -m tools.test_usb_power "$HUB_LOCATION" "$HUB_ID" 1 off
python3 -m tools.test_usb_power "$HUB_LOCATION" "$HUB_ID" 1 on
```

The location, ID, and port above are placeholders. On each intended port,
verify VBUS with a USB voltage meter or simple USB-powered LED. Verify that
switching either port leaves the other port and camera working. Check power
at boot and after unplugging and reconnecting the hub. Confirm that each
accessory starts when 5 V is restored. The app shows the hub's power report
and has no optical sensor.

Keep the laser port unconfigured until the laser's class and optical power
are known and an independent physical enable/shutoff and internal beam stop
are installed and validated. The hub can energize the port during boot or
reconnect. Use the physical shutoff to prevent unintended illumination.

#### Enable verified devices

In `config.json`, set `equipment.ap2_address` and/or `equipment.usb`. Use
`null` for an unconfigured device. Example USB configuration for the LED alone:

```json
{
  "location": "1-1.3",
  "vid_pid": "2109:2822",
  "ports": {"led": 2}
}
```

Add a distinct `laser` port to `ports` only after physical validation. Start
the monitor in an interactive mock-instrument session:

```bash
python3 monitor.py --mock-sensors --equipment live --inline-fan-off
```

Pass `--inline-fan-off` after physically switching the inline fan off. The
app accepts AP2 start requests in indoor mode only. Enter outdoor mode only
after verifying the AP2 is stopped, then operate the inline fan manually.
After using outdoor mode, restart the app with the inline fan off to authorize
AP2 starts again. The inline fan and AP2 still need operator supervision to
ensure only one operates. Stop the AP2 before closing the application.

#### COLBOR CF3 V2 connection capture

From the extracted `~/wind-tunnel` folder on the Pi, use the optional
`python3-bleak` package installed above. Keep the Pi and COLBOR in the same
positions for all three scans. Use a new filename for each run:

```bash
python3 -m tools.test_colbor --guided --output colbor-capture.jsonl
```

Press Enter at each prompt to start the off, powered-on, and remote-activity
scans. Wait for the remote prompt during the third scan. Use a remote action
that does not start fog, such as a density adjustment if your remote supports
it while idle. Each scan takes 25 seconds by default. Use `--seconds` to
change the duration per phase.

The single JSON Lines file labels every observation by phase and includes
UTC timestamps, time since the run started, names, addresses, signal strength,
service UUIDs, and manufacturer and service data in hex. Compare the phase
summaries for devices or payloads that appear when the COLBOR powers on or
the remote is used. Scans can also include nearby BLE devices. If you press
Ctrl+C, the output retains the observations collected so far.

If an address consistently tracks the COLBOR, substitute it below. Keep the
unit powered on during the scan and connection attempt:

```bash
COLBOR_ADDRESS='AA:BB:CC:DD:EE:FF'
python3 -m tools.test_colbor --label connection --connect "$COLBOR_ADDRESS" --output colbor-gatt.jsonl
```

The connection test inventories GATT service and characteristic UUIDs and
properties, then disconnects. It does not pair, subscribe, or send device
commands. Connection errors are saved alongside the advertisements. A
successful connection identifies a reachable BLE peripheral and its services.
An empty scan or failed connection alone cannot distinguish an unavailable
BLE connection from a remote that uses a different radio protocol.

#### Validation pending

- Pi model, HDMI touch support, C920 and wired camera buttons on a cold offline boot.
- AP2 firmware compatibility, bonding, actual fan response, filter reports,
  and startup behavior after restoring AC. Exact inline fan model and motor
  load requirements remain open.
- Hub revision, per-port VBUS behavior, accessory models and power-restoration behavior.
- COLBOR CF3 V2 wireless protocol. Compare BLE scans with the unit off, on
  and during remote activity. Confirm the remote's stop behavior, wake and
  timeout, and verify fog-fluid filtration before adding smoke control.
- Physical duct fit and leak tests, measured peak suction before finalizing
  DP3, and independent calibration of both operating modes. Smoke automation
  and repeatable test sequences depend on measured airflow and verified
  equipment feedback.

### Connecting real sensors later

Run these additional commands when the pressure sensors and environmental board are ready. The app works offline after package installation.

```bash
sudo apt install python3-venv python3-gpiozero python3-lgpio
sudo raspi-config nonint do_i2c 0
cd "$HOME/wind-tunnel"
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install smbus2 RPi.bme280
.venv/bin/python monitor.py --camera 0
```

For actual acquisition, set up `config.json` before running the app. If you start with two sensors, remove the `gauge` entry from `channels`. If you omit the BME280, set its address to `null` and set air temperature, station pressure in Pa, and relative humidity in `fallback_environment`. Preset temperature is marked on the overlay. A 25 Hz pressure rate and 30 fps at 720p are configured targets. Measure the rates on your Pi by inspecting the timestamps in the output CSVs.

The keyboard controls are Z for fan-off tare, R for recording, D for compact or detailed overlay, F for display freeze, M for mode, P for probe, and Q to quit. The processed speeds use a 0.30 s smoothing time constant plus the sensor’s internal averaging. The CSV retains raw and filtered pressure, offsets, statuses and density. Video is MJPEG AVI with the detailed overlay. `frames.csv` maps each encoded frame to its host capture time in the same monotonic clock as `sensors.csv`. Use that timing for analysis if the webcam drops frames. AVI playback is nominally 30 fps. Expect up to roughly 1.2 GB per 10 minutes at 2 MB/s if footage is difficult to compress. Use `"record_video": false` for CSV-only runs. Freeze affects the monitor display while acquisition and recording continue.

Once real sensors are commissioned, replace the mock kiosk launch line in `~/.config/labwc/autostart` with the live monitor command. The launch uses XWayland for fullscreen with Qt-backed OpenCV. [Raspberry Pi kiosk documentation](https://www.raspberrypi.com/tutorials/how-to-use-a-raspberry-pi-in-kiosk-mode/)

```bash
cd "$HOME/wind-tunnel" && QT_QPA_PLATFORM=xcb .venv/bin/python monitor.py --camera-buttons >> monitor.log 2>&1 &
```

## Calibration and acceptance

1. **Bench test the fittings.** Plug the remote ends and use a syringe plus water manometer or reference calibrator to apply a small known pressure to the assembled instrument line. Verify sign, the absence of pressure decay beyond measurement drift and fair agreement with the reference. Cap both pneumatic references when leak-testing the plumbing alone. When testing a complete SDP circuit, expect through-flow unless both sides terminate in sealed volumes. For the pitot, confirm that closing its mouth holds pressure and opening it vents the line. Test several points around 2–15 Pa using a calibrated low-pressure reference or inclined manometer. A vertical water tube with a 1 mm ruler cannot resolve the low indoor readings well.
2. **Tare and survey the ranges.** Power the electronics with both fans stopped, equalize the ports, warm the sensors and press Zero. Check for residual offsets and repeatability. Assemble the intended indoor setup and log stable holds from minimum to maximum usable speed with the 8-inch fan connected and unpowered. Repeat outdoors with the AP2 excluded and the inline fan powered. Tee the independent gauge manometer to P2 and shield its ambient end. Confirm that DP1 and DP2 are positive, DP3 is negative, and none approach their range limit.
3. **Check the printed probe.** Start with an empty test chamber, clean air, the 25 mm probe and then the 51.2 mm probe. At several stable fan points compare each against a borrowed calibrated low-blockage anemometer or reference pitot and micro-manometer at the corresponding position. Compare sequential measurements at the same stable setting to minimize mutual blockage. If the printed probe differs consistently, use the reference instrument for the bulk-flow calibration and keep the displayed pitot reading labeled local. If it varies with yaw, smoke deposition or depth, inspect the tip finish and leaks before using the result.
4. **Traverse and fit.** At each of at least five stable fan settings per configuration where the controller permits, record 20–30 seconds after settling and repeat while decreasing speed. Use a 5×5 equal-area grid of reference velocity points in the empty chamber and average them. For the 102.4 mm nominal square, the grid centers are 10.24, 30.72, 51.20, 71.68 and 92.16 mm from each wall. The printed top-insert probes give two center-plane samples and help show the velocity profile. Use a movable reference for the full grid. Log contraction pressure with the reference installed, then check for a change in contraction pressure when the probe is replaced with the blank. Fit the multiplier through the origin, `C = sum(v_ideal × v_mean) / sum(v_ideal²)`. Enter the per-mode results in `contraction_coefficient`. If only centerline measurements are available, retain the ideal label and report the centerline comparison separately.
5. **Validate the result.** Check the fitted speeds at a held-out fan setting in both modes and report error and repeatability. A practical first acceptance target is within the larger of 0.3 m/s or 5% of the reference above the low-speed uncertainty floor. Check whether the same coefficient fits both modes and keep two only if the measured difference is repeatable. A model or support that significantly blocks the section can alter the profile or the pressure-to-speed relationship. Repeat the comparison if these, the screens, the rake or the duct geometry change. Qualify the visualization plumbing before recording pressure alongside fog.

CAD validation checked single valid solids, closed STL meshes, the probe and blank assembly clearance, and the probe port geometry. Software validation used simulated measurements with the pressure decoders, overlay and CSV/AVI output on Windows. Physical fit, leak rate, airspeed, smoke compatibility, C920 throughput and Pi GPIO/I²C behavior require bench measurements.
