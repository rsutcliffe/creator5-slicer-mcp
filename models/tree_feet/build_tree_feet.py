"""Four levelling cups for the feet of a Christmas tree stand on an uneven floor.

Each cup holds the stand's rubber foot cap and raises it: the four floors are 2, 4, 6 and 8 mm thick, so the
four feet add 2, 4, 6 and 8 mm, one 2 mm step apart. Put the tallest under the lowest corner.
The cup's outside splays out towards the floor, for a wide footing. It prints as it stands, floor on the bed,
so the splay is an overhang that grows downwards of nothing: no supports, no brim.
Print it in PETG or PLA at 4 walls. Run it with text-to-cad's command, from this folder:
    cad server start
    cad run build_tree_feet.py       (writes four STEP files and a plate of all four into out/, prints the checks)
    cad server stop
Give TreeFeet_plate.step to slice_model.
"""
import build123d as bd
from cad import step

FOOT = 10.0           # the rubber cap on the stand's leg, measured from the photograph; MEASURE IT and change this
CLEARANCE = 0.3       # added to the bore, so the cap drops in without force
BORE = FOOT + CLEARANCE
DEPTH = 8.0           # how far the cup holds the foot
WALL_TOP = 2.0        # wall at the lip
SPLAY = 5.0           # how much wider the outside is at the floor than at the lip, in diameter
STEPS = (2.0, 4.0, 6.0, 8.0)    # floor thickness under the foot = the height each foot adds
LEAD_IN = 0.5         # chamfer at the lip, to guide the foot in
GAP = 6.0             # between feet on the plate


def foot(floor):
    low = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    top = BORE + 2 * WALL_TOP
    body = bd.Cone((top + SPLAY) / 2, top / 2, floor + DEPTH, align=low)    # wide at z=0, the floor
    body -= bd.Pos(0, 0, floor) * bd.Cylinder(BORE / 2, DEPTH + 1, align=low)
    body -= bd.Pos(0, 0, floor + DEPTH - LEAD_IN) * bd.Cone(BORE / 2, BORE / 2 + LEAD_IN, LEAD_IN, align=low)
    assert len(body.solids()) == 1 and body.is_valid, "the foot is not one sound solid"
    body.label = f"TreeFoot_plus{floor:g}"
    return body


@step("out/TreeFoot_plus2.step")
def foot_plus2():
    return foot(2.0)


@step("out/TreeFoot_plus4.step")
def foot_plus4():
    return foot(4.0)


@step("out/TreeFoot_plus6.step")
def foot_plus6():
    return foot(6.0)


@step("out/TreeFoot_plus8.step")
def foot_plus8():
    return foot(8.0)


feet = [foot_plus2, foot_plus4, foot_plus6, foot_plus8]


@step("out/TreeFeet_plate.step")
def plate():
    pitch = BORE + 2 * WALL_TOP + SPLAY + GAP
    parts = [bd.Pos((n - 1.5) * pitch, 0, 0) * foot(f) for n, f in enumerate(STEPS)]
    return bd.Compound(parts, label="TreeFeet_plate")


if __name__ == "__main__":
    for f, made in zip(STEPS, feet):
        box = made().shape.bounding_box()
        size = [round(v, 2) for v in (box.size.X, box.size.Y, box.size.Z)]
        print(f"+{f:g} mm foot: across the floor and height (mm) {size}, bore {BORE:.1f}, wall at lip {WALL_TOP}")
        assert size[2] == f + DEPTH and size[0] == BORE + 2 * WALL_TOP + SPLAY, size
    box = plate().shape.bounding_box()
    print("plate (mm):", [round(v, 1) for v in (box.size.X, box.size.Y, box.size.Z)])
