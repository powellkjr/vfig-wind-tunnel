# Design decisions and verification

## Interface and survey coverage

The original December 20 sensor handoff called for a separately printed, magnetically retained, full-span wand supported at both ends with a shared pressure outlet. The layout was developed from the supplied Small Duct Section and Test Section Wall Module Fusion references, the smoke strut and plug meshes, and the existing wind tunnel project.

| Feature | Final nominal design | Reason |
| --- | --- | --- |
| Duct | 102.4 mm square clear span, 125.6 mm outside flange, 75 mm long, original corner/interface contours | Match the small duct and existing modular joints. |
| Slot stations on A and C | x = −39, −19.5, 0, +13, +26, +39 mm on both walls | Added sixth station on the positive side; preserve matching coordinates across the duct. |
| Wand | 7 mm nominal sensing face width, tapered tail, 16 mm chord, supported full span | Retain the original tapered concept and reduce clearance in the slot. |
| Slot fit | 8.6 × 16.6 mm opening; 8 × 16 mm end footprint | 0.3 mm nominal clearance per side for the integral ends; no bulky external carrier base. |
| Pressure passage | Ø3.5 mm shared blind bore, one outlet | Select an individual tap using a screw and share the hose connection. |
| Heads | 12 × 46 mm dome profile, two magnets each | Match the established external cover profile and magnetic attachment. |

Look downstream with A at top, B at right, C at bottom and D at left. Use +x right and +y up. The tap CSV is the released nominal coordinate map. At A the twelve tap centers from the outlet are y = +47, +40, +32, +24, +16, +8, 0, −10, −20, −30, −40, −47 mm. At C the y signs reverse while x stays fixed. The added three taps extend coverage toward both walls. Retain the eight- and ten-millimetre pitch regions (seven millimetres at the outer ends). The resulting 72 combinations per outlet side and 114 distinct positions are geometric coverage. Square-wall effects and wand blockage make position and orientation important even at equal radius.

## Mechanical and printing decisions

- The outlet dome and wand print separately. The outlet underside is flat for printing, and the end register/extra material is integrated into the wand at both ends. The wand prints screw face down. Glue the outlet dome onto the wand after printing.
- Two asymmetric registering sockets align the glued outlet and maintain the continuous Ø3.5 mm pressure passage. Two identical hexagonal pins replace loose round filament offcuts. The pins are 1.8 mm across corners and 4 mm long, with a long flat for printing. Round sockets are Ø2.1 × 2.3 mm deep. The opposite dome receives and retains the supported end.
- The user measured 0.8 mm clearance in the earlier model. Increasing the chord from 15 to 16 mm, while retaining the centered outlet, reduces nominal end clearance to 0.3 mm per side. The deeper path from the screw face is acceptable provisionally; test actual insert reach and passage continuity.
- Ten blanking covers retain the narrow dome shape. The receiver has the same 22 × 4.8 × 10 mm grip flag. Recessed 0.6 mm arrows on the broad grip face show downstream direction. The old top-arrow cut was removed. Use the arrow to orient the grips on either side.
- Preserve the four existing smoke covers on B and D. Each wall has two raised seats at y = −24 and +24 mm. Each seat tapers Ø26 to Ø16 over 5 mm, with a Ø9.4 D-shaped through opening and flat 3.5 mm from center toward the inlet. Four magnets on an 18 mm radius match the existing covers. The centers are 48 mm apart, leaving 2 mm between Ø46 covers. Nominal D-flat/radial clearance to the original cover is 0.2 mm (0.6 mm to the handoff magnetic variant). Check the actual printed cover and polarity.
- All new magnets are nominal Ø6 × 2 mm with parameterized 6.4 × 2.2 mm pockets and 0.4 mm face skins. The frame uses rectangular 6.4 × 6.4 × 2.2 cavities to accommodate discs on edge. Horizontal roofs provide three distinct insertion pauses when the frame prints on an end. The domes/blank magnets print flat within their respective pockets. No exposed magnet cavities or separately fitted wall capsules are required.

## Confirmed hardware and fit assumptions

Package photographs dated December 21, 2026 identify the available hardware.

| Part | Confirmed specification | Application |
| --- | --- | --- |
| [McMaster-Carr 93502A109](https://www.mcmaster.com/products/93502A109/) | Symmetric brass heat-set insert, M2.5 × 0.45 thread, 3.6 mm installed length, pack of 50 | Wand taps |
| FHS1002505-025M1 | DIN 7991 M2.5 × 5 mm countersunk fully threaded screw, property class 10.9, pack of 25 | Wand tap closures |
| [McMaster-Carr 97171A350](https://www.mcmaster.com/products/97171A350/) | Flanged brass heat-set insert, M5 × 0.8, 9.5 mm installed length; catalog maximum hole diameter 6.4 mm | Larger tunnel fittings, subject to joint fit |
| [McMaster-Carr 91290A242](https://www.mcmaster.com/products/91290A242/) | Black-oxide alloy steel socket-head screw, M5 × 0.8 × 20 mm | Larger tunnel fittings, subject to joint fit |

The [McMaster insert catalog](https://www.mcmaster.com/products/ultrasonic-inserts/) specifies a #22 drill (3.99 mm) and a maximum hole diameter of 3.99 mm for 93502A109. A [DIN 7991 M2.5 × 5 class 10.9 screw reference](https://www.newstarfastenings.com/en-gb/products/m25-x-5-socket-countersunk-din-7991-steel-109-self-finish) gives a 5 mm head, 90° angle, 1.55 mm maximum head height and 1.5 mm hex drive. The exact screw package and insert OD still need physical measurement.

Fusion v14 was modeled using provisional 4 mm screw and insert lengths, Ø4 mm insert OD, Ø3.6 mm pilot, Ø5 mm head and 90° seat. The actual screw is 1 mm longer and the insert is 0.4 mm shorter. The modeled pilot is 0.39 mm smaller than the catalog drill size; test printed pilot diameters up to 3.99 mm before changing the insert pocket. Confirm the screw seats flush and clears the shared bore, and the insert does not distort the countersink. The v14 CAD and STL have not yet been adjusted to these confirmed hardware specifications.

An insert must pass through the countersink throat without breaking the finished seat, and the installed insert and screw must leave the shared passage clear. A smooth 3.175 mm rod was proposed as a removable passage protector (0.1625 mm nominal radial clearance in the bore). Verify that it slides freely before using it as installation tooling.

## Junction pressure pickup

The user-added cPressureJunction component contains a 2 mm plate (125.6 mm square envelope) and a modified small junction ring half. The plate creates a channel leading from the region beneath it to the pressure outlet through the mating faces of the ring. Install the parts so the channel and outlet communicate while the surrounding joint seals. The pressure path must remain unobstructed by adhesive or gasket. The new ring half is exported separately; the mating half comes from the existing junction set. Check the physical sealing faces and confirm the intended pressure reference before treating this pickup as a static input. The junction is intended for pressure below the plate, with its own tubing connection.

## Verification status

| Check | Result |
| --- | --- |
| Fusion saved master | v14; zero timeline warnings after suppression of obsolete V9 slot cut. Retired features remain in history. |
| Wand assembly fit | Zero computed interferences among 16 installed occurrences (frame, wand, outlet, receiver, ten blanks, two pins). |
| Mesh integrity | Eight binary STL files exported; paired-edge closure checked for every mesh. |
| Smoke accessory fit | Original reference geometry measured and corresponding seats recreated. Physical fit untested. |
| Junction | Two solid bodies exported, flat bed faces identified. Mating ring, pressure path and sealing require physical confirmation. |
| Printability | Flat print orientations and nominal magnet roof heights established. Actual slicer toolpaths, material shrinkage, bridging and first-layer expansion are untested. |
| Measurement | Point selection, repeatability, leakage, disturbance, static reference and calibration remain to be characterized experimentally. |

This revision supersedes the original nine-tap/five-station proposal, separate socket, round blank substitutes, Ø8 frame pockets and narrow top-arrow design. Earlier intermediate exports are development artifacts. Use the native archive and STL set in this folder.
