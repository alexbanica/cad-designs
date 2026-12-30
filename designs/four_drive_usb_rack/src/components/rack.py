"""Native rack body in rack coordinates."""
import parameters as p
from components import features as f


def end_starts():
    return (("Front", 0.), ("Rear", p.REAR))


def build(bodies, guide_height):
    if guide_height not in p.HEIGHTS.values():
        raise ValueError(f"Unqualified guide height: {guide_height}")
    rack = bodies["Rack"]
    f.box(rack, "ContinuousFloor", 0, 0, 0, p.W, p.D, p.BASE)
    for index, (x, thickness) in enumerate(p.GUIDES, start=1):
        for end, y in (("Front", p.FRONT), ("Rear", p.REAR - p.GUIDE)):
            f.box(rack, f"{end}Guide{index}", x, y, p.BASE,
                  thickness, p.GUIDE, guide_height)
    for index, x in enumerate(p.BAYS, start=1):
        for end, y in end_starts():
            for side, stop_x in (("Left", x), ("Right", x + p.BAY - p.STOP)):
                root_x = stop_x - p.STOP_ROOT if side == "Left" else stop_x + p.STOP
                f.box(rack, f"{end}Root{index}{side}", root_x, y, p.BASE,
                      p.STOP_ROOT, p.STOP, p.STOP)
                f.box(rack, f"{end}Stop{index}{side}", stop_x, y, p.BASE,
                      p.STOP, p.STOP, p.STOP)
    return rack
