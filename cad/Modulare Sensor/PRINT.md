# Print and assembly guide

Dimensions and STL units are millimetres. The supplied meshes are positioned on the build plane. Check the preview against the orientations below.

## Parts and hardware

| Mesh | Qty | Orientation / purpose |
| --- | ---: | --- |
| Print-40 | 1 | Frame, duct end on bed with flow axis vertical. |
| Print-41 | 1 | Outlet dome, flat glue face down. |
| Print-42 | 1 | Receiver dome, flat face down. |
| Print-43 | 10 | Slot blanks, ID-register end down. |
| Print-46 | 1 | Wand, flat upstream tap face down. |
| Print-47 | 2 | Identical alignment pins, long hex flat on bed. |
| Channel plate | 1 per pickup | 2 mm plate, broad face down. |
| Junction ring | 1 per pickup | Modified ring half, broad flat face down; reuse mating half. |

- 64 nominal Ø6 × 2 mm magnets for a complete wand installation (40 frame, 2 outlet, 2 receiver, 20 blanks); existing smoke cover magnets are reused.
- 12 McMaster-Carr 93502A109 M2.5 × 0.45 heat-set inserts (3.6 mm installed length) and 12 DIN 7991 M2.5 × 5 mm countersunk screws (FHS1002505-025M1). Eleven screws are installed during a single-point reading. The v14 model still uses preliminary hardware dimensions. Check the insert fit and screw seating before printing the full wand; see [confirmed hardware and fit assumptions](DESIGN.md#confirmed-hardware-and-fit-assumptions).
- Four existing smoke covers or compatible smoke accessories, small junction hardware and seals, pressure tubing, suitable adhesive for the outlet joint.
- PETG was the starting material in the handoff. Tune fit and bridging to the actual filament, printer and slicer; no process profile has been qualified.

## Magnet pauses

For the frame, load the discs on edge with flat faces parallel to the local wall. Match the polarity to the corresponding covers and keep magnets wholly below the next toolpath.

| Part | Nominal cavity roof above bed | Magnets to insert |
| --- | ---: | ---: |
| Frame, first row | 22.7 | 16 |
| Frame, middle row | 40.7 | 8 |
| Frame, final row | 58.7 | 16 |
| Outlet and receiver (each) | 2.6 | 2 |
| Slot blank (each) | 6.2 | 2 |

Choose pauses in the actual slicer immediately before the first layer closing each cavity. Inspect the toolpath and verify the magnet is flush or below the opening, with the intended 0.4 mm skin on the magnetic face. Check magnet orientation using the real mating part before resuming. Confirm bridging and layer adhesion over the pocket in a small sample.

## Assembly and first-article checks

1. Print a short three-port coupon or use a sliced sample of the tight 8 mm pitch region. Confirm the heat-set inserts can enter the pilots without ruining the countersinks. Check first-layer expansion, screw head seating, thread engagement and access to the pressure bore. Fit a passage-protection rod only if it slips freely, and remove it after installation.
2. Trial-fit a blank and the reused smoke cover to the frame. Check the tight fits and magnetic retention. Confirm that the 0.3 mm nominal slot clearance permits inserting and withdrawing the wand smoothly without rocking excessively.
3. Dry-fit the two identical hex pins into the matching sockets in the outlet and wand. Verify flat seating and a continuous Ø3.5 mm pressure passage. Glue around the passage, keeping adhesive clear of the channel and screw seats. Allow the joint to cure.
4. Insert the supported wand, seat the receiver, and cover the other ten slots. Keep the sensing screws upstream and the flag arrows downstream. Connect tubing to the outlet without loading the magnetic joint.
5. Seat the junction ring and 2 mm plate so the highlighted channel surfaces communicate with the outlet. Fit the existing mating ring half. Verify that gaskets and fasteners seal the perimeter without obstructing the pressure path.
6. Check every tap for communication to the outlet, then plug all taps and test leakage through the screws, bonded joint and blind end. Check the junction pickup independently for continuity from below the plate and joint leakage.
7. Establish zero and a static reference, compare the wand with a known probe in clean air, and survey the empty tunnel at multiple fan settings. Record configuration, station and tap using the CSV. Check repeatability, blockage and wake effects before interpreting results quantitatively.

Digital checks support trial printing. Record actual printer clearances, pause layers, fastener dimensions, leakage and calibration results before declaring the design validated.
