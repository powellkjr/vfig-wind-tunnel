Washer Coin Blank Generator v1.7

What's new
- Separate top face color layer controls T1-T4 and bottom face color layer controls B1-B4.
- Each layer has an enable checkbox and B-diameter percentage slider (0 all A, 100 all B).
- Number from INSIDE OUT: T1 is nearer the middle than T4, B1 is nearer the middle than B4.
- Enable consecutive layers beginning with T1/B1. For three top and bottom layers, enable 1,2,3 and turn off 4.
- The remaining central height uses the Middle B percentage slider.
- Structural bottom/top cover settings still control the washer enclosure; color layer counts are independent.
- Color separation supports 0.001 mm steps. Starting value is 0.005 mm.

Example, three top layers, outermost layer A and two inner layers B:
T1 enabled B=100, T2 enabled B=100, T3 enabled B=0, T4 disabled.
The suggested T1=0,T2=0,T3=100 does the REVERSE: two inner A and outer B.

One-file PrusaSlicer workflow, tested by user with v1.6:
1. In OpenSCAD select Color preview, Weighted, dual_color, preview settings as desired.
2. Press F6 and export STL, not the cutaway F5 preview.
3. Import the STL into PrusaSlicer and choose Split to parts (not objects).
4. Assign extrusion/material to the A and B printable parts.
5. Set the cavity shell to NEGATIVE VOLUME. Otherwise it could fill the washer space.
6. Inspect the bottom, middle, and top layers in sliced preview and insert a print pause before the first cavity roof layer. Check the pause carefully against actual slice.

The 0.005/0.002/0.001 gap exports have been checked for separate watertight mesh shells using OpenSCAD and trimesh, but NOT tested inside PrusaSlicer; 0.001 may be too small for PrusaSlicer to retain. Keep 0.01 if the smaller gaps fail.
If layers with B=100 touch other B zones, their bodies can become one connected shell. Disconnected B islands or material A islands can lead to more than three parts after splitting. This is expected and needs manual assignment. Do not print before inspecting how the slicer interprets those shells.

Console debug string: COIN_DEBUG_V1_7. Paste the whole line for troubleshooting.


v1.7.1: The console prints SUGGESTED_EXPORT_FILENAME: <OutputMode>-<BlankType>-<PauseLayer>.stl. Solid blanks show NA. OpenSCAD does not automatically set the save dialog filename.

PrusaSlicer: To fill all printable plastic regions solid, set Print Settings > Infill > Fill density = 100%; preserve the washer cavity as a negative volume. This does not eliminate the necessary first bridge across the washer pocket. Alternatively use a height-range modifier, and ensure the top cover has at least 3 solid layers.

Version 1.7.2: SUGGESTED_EXPORT_FILENAME is now the final ECHO line in the OpenSCAD console.
