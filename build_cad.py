"""Build instrument parts from the author's Large/Small Duct Section STEP files.

Run with a Python interpreter that can import FreeCAD, Part and MeshPart.
"""
import argparse
import math
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

V = App.Vector
STATION = 37.5
ROOF = 51.2
PAD_TOP = 60
PLATE_BOTTOM = 60.5  # Allow 0.5 mm for the compressed gasket.
STEM_Y = 53
SCREWS = [(-10, 47), (-10, 61), (10, 47)]


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))


def static_ports(source, half_bore):
    duct = Part.read(str(source))
    bore = min(duct.slice(V(0, 1, 0), STATION), key=lambda w: w.BoundBox.XLength)
    if not math.isclose(bore.BoundBox.XLength, 2 * half_bore, abs_tol=0.01):
        raise ValueError(f"Unexpected source bore in {source.name}")
    for direction in (V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1), V(0, 0, -1)):
        face = V(0, STATION, 0) + direction * half_bore
        # 4.2 mm pilot for a hand-tapped M5 fitting, ending short of the bore.
        duct = duct.fuse(Part.makeCylinder(5, 9.2, face - direction * 0.2, direction))
        duct = duct.cut(Part.makeCylinder(0.5, 9.5, face - direction * 0.2, direction))
        duct = duct.cut(Part.makeCylinder(2.1, 5.2, face + direction * 4, direction))
    return duct


def probe_socket(duct):
    duct = duct.fuse(box(-15, 43, 54, 30, 22, PAD_TOP - 54))
    duct = duct.cut(box(-5.2, 47.8, 51, 10.4, 12.4, 10))
    for x, y in SCREWS:
        duct = duct.cut(Part.makeCylinder(2.1, 5, V(x, y, PAD_TOP - 4.9)))
    return duct


def plate(depth=None):
    z = PLATE_BOTTOM
    part = box(-15, 43, z, 30, 22, 4).fuse(
        box(-5, 48, ROOF, 10, 12, z - ROOF + 0.1)
    )
    for x, y in SCREWS:
        part = part.cut(Part.makeCylinder(1.65, 4.2, V(x, y, z - 0.1)))
    if depth is None:
        return part

    tip_z = ROOF - depth
    # Rounded leading edge and tapered trailing edge of the support stem.
    profile = Part.Wire([
        Part.Arc(V(-3, STEM_Y, tip_z), V(0, STEM_Y - 3, tip_z),
                 V(3, STEM_Y, tip_z)).toShape(),
        Part.makeLine(V(3, STEM_Y, tip_z), V(0, STEM_Y + 6, tip_z)),
        Part.makeLine(V(0, STEM_Y + 6, tip_z), V(-3, STEM_Y, tip_z)),
    ])
    part = part.fuse(Part.Face(profile).extrude(V(0, 0, depth + 0.1)))
    part = part.fuse(Part.makeCylinder(2.5, STEM_Y - STATION + 2,
                                      V(0, STATION, tip_z), V(0, 1, 0)))
    part = part.fuse(Part.makeCylinder(2, 10.1, V(0, STEM_Y, z + 3.9)))
    vertical = Part.makeCylinder(1, z + 14.2 - tip_z, V(0, STEM_Y, tip_z - 0.2))
    horizontal = Part.makeCylinder(1, STEM_Y - STATION + 0.2,
                                   V(0, STATION - 0.1, tip_z), V(0, 1, 0))
    return part.cut(vertical.fuse(horizontal))


def export(name, part, output):
    part = part.removeSplitter()
    if not part.isValid() or len(part.Solids) != 1:
        raise ValueError(f"{name} must be one valid solid")
    part.exportStep(str(output / f"{name}.step"))
    mesh = MeshPart.meshFromShape(Shape=part, LinearDeflection=0.07,
                                  AngularDeflection=0.15, Relative=False)
    if not mesh.isSolid():
        raise ValueError(f"{name} mesh is open")
    mesh.write(str(output / f"{name}.stl"))
    print(f"{name}: {mesh.CountFacets} facets, {part.Volume:.0f} mm³", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="Folder containing the two STEP sources")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "cad")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    large = static_ports(args.reference / "Large Duct Section.step", 102.4)
    small = static_ports(args.reference / "Small Duct Section.step", ROOF)
    for name, part in (
        ("P1-static-duct", large),
        ("P2-instrument-duct", probe_socket(small)),
        ("probe-blank", plate()),
        ("pitot-25mm", plate(25)),
        ("pitot-51mm", plate(51.2)),
    ):
        export(name, part, args.output)


if __name__ == "__main__":
    main()
