"""Qualified enclosure sizes and design dimensions in mm. Rack coordinates unless noted."""
from math import isfinite

FRAMES = ("FrameLeft", "FrameRight")
BARS = ("BarFront", "BarRear")
BRIDGE = FRAMES + BARS
BODIES = ("Rack", *BRIDGE)
DRIVE = (20.9, 115.3, 80.)
DESKTOP = (41.9, 178.75, 125.)
BASE, OUTER, STOP = 3., 3., 3.
STOP_ROOT = 1.  # Outside the bay, to join each stop to its guide along a face
BAY, DEPTH, PITCH = 22.5, 116.9, 28.
DIVIDER = PITCH - BAY
GUIDE, GUIDE_H = 16., 50.
HEIGHTS = {"baseline": GUIDE_H, "repeat": GUIDE_H, "guide45": 45.}
FRONT = STOP
REAR = FRONT + DEPTH
W, D = 2*OUTER + BAY + 3*PITCH, REAR + STOP
CX, CY = W/2, D/2
BAYS = tuple(OUTER + i*PITCH for i in range(4))
GUIDES = ((0., OUTER), *((x + BAY, DIVIDER) for x in BAYS[:3]), (W-OUTER, OUTER))

SLIDE, JOINT, ENGAGE, ROOT = .25, .30, 1., 1.
PLAY_X, PLAY_Y = (BAY-DRIVE[0])/2, (DEPTH-DRIVE[1])/2
PLUG = (16., 12.)  # Assumed width and height at either enclosure end
APPROACH = 30.

FRAME_W, INNER, FOOT, FOOT_H = 10., 118.5, 160., 6.
BRIDGE_W = INNER + 2*FRAME_W
LEFT, RIGHT = CX-INNER/2, CX+INNER/2
FOOT_Y = CY - FOOT/2
LOWER_GAP, AIR = 6., 30.
LOWER_Y = CY - DESKTOP[1]/2
LOWER_X = (CX - LOWER_GAP/2 - DESKTOP[0], CX + LOWER_GAP/2)
BAR_H, BAR_D = 10., 14.
BAR_Z = DESKTOP[2] + AIR
RISE = BAR_Z + BAR_H
BAR_Y = (0., D-BAR_D)
CATCH_ZONE = (FRONT + GUIDE, REAR - GUIDE)

DIM, NOISE, MESH_DEFLECTION, MESH_BOUND = .01, 1e-6, .05, .1
REPEAT_REL, MESH_REL = .00001, .01
PLATE, DENSITY, DRIVE_G = 256., .00125, 260.
# Outward normals of the faces placed on the bed, in assembly coordinates.
BED = {"Rack": (0, 0, -1), "FrameLeft": (-1, 0, 0), "FrameRight": (1, 0, 0),
       "BarFront": (0, 0, -1), "BarRear": (0, 0, -1)}


def guide_height(case):
    height = HEIGHTS[case]
    if not isfinite(height) or height != (45 if case == "guide45" else 50):
        raise ValueError(f"Unqualified guide height for {case}: {height}")
    return height


def inputs():
    return {k: v for k, v in globals().items() if k.isupper()}
