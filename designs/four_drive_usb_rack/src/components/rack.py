"""Native rack body and shared indexing locations in rack coordinates."""
import parameters as p
from components import features as f


def index_seats():
    """Bounds of the three left and three right open-top indexing seats."""
    width = p.LAND_W
    depth = p.LAND_D
    y = p.LAND_Y
    z = p.RAIL[2][1] - p.SEAT_DEPTH
    for side in ("Left", "Right"):
        for index, shift in enumerate(p.INDEX, start=1):
            left_x = p.TOOTH_X + shift - p.SLIDE
            x = left_x if side == "Left" else p.W - left_x - width
            yield f"{side}Index{index}", (x, y, z, width, depth, p.SEAT_DEPTH)


def build(bodies):
    rack = bodies["Rack"]
    f.box(rack, "ContinuousFloor", 0, 0, 0, p.W, p.D, p.BASE)
    f.box(rack, "SharedFrontWall", 0, p.WALL_Y, p.BASE, p.W, p.WALL, p.WALL_H)
    f.box(rack, "RearDriveStop", 0, p.REAR, p.BASE, p.W, p.STOP, p.REAR_H)
    for index, (x, thickness) in enumerate(p.GUIDES, start=1):
        f.box(rack, f"FrontGuide{index}", x, p.FRONT, p.BASE,
              thickness, p.GUIDE, p.GUIDE_H)
        f.box(rack, f"RearGuide{index}", x, p.REAR - p.GUIDE, p.BASE,
              thickness, p.GUIDE, p.GUIDE_H)
    f.pad(rack, "TransverseDovetail", "YZ", 0, p.RAIL, p.W)
    for name, dimensions in index_seats():
        f.cut_box(rack, name, *dimensions)
    return rack
