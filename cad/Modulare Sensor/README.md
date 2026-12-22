# Modular sensor section

The modular sensor section adds a removable, full-span pressure wand to the 102.4 mm small wind tunnel duct. It supports a repeatable survey of local pressure across the flow section while retaining the existing smoke accessories. The separate junction pressure pickup provides a pressure connection through a 2 mm channel plate at a duct joint.

This is the first-print design checkpoint, based on Fusion **Pressure Wand - Master Layout v14** in the VFIG Wind Tunnel - Pressure Wand project. The model has been checked digitally. Printed fit, sealing and measurement accuracy still need commissioning.

## Files

| File | Purpose |
| --- | --- |
| [Modular sensor master.f3d](<Modular sensor master.f3d>) | Editable Fusion assembly, including the junction and plate, with named parameters and reference geometry. |
| [Design decisions](DESIGN.md) | Geometry, rationale, requirements, and unresolved issues. |
| [Print and assembly guide](PRINT.md) | Quantities, orientations, magnet pauses, assembly and checks. |
| [Twelve-tap-map.csv](Twelve-tap-map.csv) | 144 nominal station/tap/orientation combinations, including 114 distinct geometric positions. |
| [Print-40.stl](Print-40.stl) through [Print-47.stl](Print-47.stl) | Bed-oriented production candidates; see the print guide for the individual roles and quantities. |
| [Channel plate.stl](<Channel plate.stl>) and [Junction ring.stl](<Junction ring.stl>) | Separate junction pressure pickup parts. |

Existing smoke covers can be reused, including the repository's [magnetic smoke plug](../../parts/cSmokePlug-Magnets-6mm.stl). Use the original matching junction hardware with the new ring half.

## Using the sensor

Select one lateral station, install the wand with the tap face upstream, and seal unused slots with the magnetic blanks. Select one of the twelve taps by removing its countersunk screw and keeping the other eleven closed. Record the outlet side (A or C), lateral station, tap index, pressure reading, static reference, fan configuration and reference flow reading. Use the CSV to recover the nominal point coordinates.

The shared bore carries the selected pickup pressure to the single hose outlet. Multiple open taps mix pressure signals. Use the existing contraction measurement as a repeatable flow reference and establish an appropriate static pressure reference before interpreting the wand pressure as velocity. The [main instrumentation guide](../../README.md) describes the pressure channels and calibration approach. The modular CAD is an additional measurement option, with physical plumbing and software integration still to be commissioned.
