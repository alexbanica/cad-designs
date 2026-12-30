"""Qualified enclosure sizes and design dimensions in mm. Rack coordinates unless noted."""
from math import isfinite

BODIES = ("Rack", "ClipLeft", "ClipRight", "FrameLeft", "FrameRight", "BarFront", "BarRear")
DRIVE = (20.9, 80., 115.3)
DESKTOP = (41.9, 178.75, 125.)
PROFILES = ((105., 9., 30.), (95., 9., 30.), (85., 9., 30.), (85., 8., 32.))
BASE, OUTER, WALL, STOP = 3., 3., 3., 3.
BAY, DEPTH, PITCH = 22.5, 81.6, 28.
DIVIDER = PITCH - BAY
GUIDE, GUIDE_H, WALL_H, REAR_H = 16., 50., 26., 8.
WALL_Y = 21.8
FRONT = WALL_Y + WALL
REAR = FRONT + DEPTH
W, D = 2*OUTER + BAY + 3*PITCH, REAR + STOP
CX, CY = W/2, D/2
BAYS = tuple(OUTER + i*PITCH for i in range(4))
GUIDES = ((0., OUTER), *((x + BAY, DIVIDER) for x in BAYS[:3]), (W-OUTER, OUTER))

SLIDE, JOINT, ENGAGE, ROOT = .25, .30, 1., 1.
ARM_X, ARM_W, ARM_T = 4.75, 5., 2.
HOOK, NOSE, V_PLAY, FACE = 1.6, .8, .5, .3
END_T, END_D, END_H, END_PLAY = 2., 9., 4., .5
INDEX = (0., 5., 10.)
# Dovetail cross section in absolute (Y, rack-local Z). Opposing flanks 1:2.
RAIL = ((3., BASE), (7., BASE), (8.5, BASE+3), (1.5, BASE+3))
TOOTH_X = ARM_X + 20
TOOTH_W, TOOTH_D, TOOTH_Y = 2., 3., 3.5
# Tip enters with sliding clearance. The straight locating land fills the seat
# at full engagement, including after the dovetail takes up its vertical play.
SEAT_DEPTH = ENGAGE + SLIDE
LAND_W, LAND_D = TOOTH_W + 2*SLIDE, TOOTH_D + 2*SLIDE
LAND_Y = TOOTH_Y - SLIDE
LEAD_H = SLIDE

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
PLATE, DENSITY, DRIVE_G, HUB_G = 256., .00125, 260., 45.
PLUG = (16., 12.)
# Unit outward normals of faces to put on the bed in assembly coordinates.
BED = dict(zip(BODIES, ((0,0,-1), (-1,0,0), (1,0,0), (-1,0,0), (1,0,0),
                        (0,0,-1), (0,0,-1))))


def profile(length, depth, height):
    values = (length, depth, height)
    if not all(isfinite(n) for n in values) or values not in PROFILES:
        raise ValueError(f"Unqualified hub {values}")
    return dict(length=length, depth=depth, height=height, shift=(105-length)/2,
                arm_y=WALL_Y-depth-2*FACE, center_y=WALL_Y-depth/2-FACE,
                underside=BASE+height+V_PLAY, stop_x=CX-length/2-END_PLAY-END_T)


def inputs():
    return {k: v for k, v in globals().items() if k.isupper()}
