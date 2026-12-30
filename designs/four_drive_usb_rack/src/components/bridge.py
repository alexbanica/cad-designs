"""Editable shelf bridge in shelf coordinates, with frame-mounted flexures."""

import parameters as p
from .features import box, cut_box, pad

RAIL_H = 10.
KEY_X = 2.
KEY_Y = 2.
KEY_W = p.FRAME_W - 2*KEY_X
KEY_D = p.BAR_D - 2*KEY_Y
KEY_BASE_H = 2.
KEY_T = 2.
NOSE_PLAY = p.JOINT
LOCK_TRAVEL = p.ENGAGE + p.JOINT
CHEEK_Y = (p.FRONT + 4., p.CATCH_ZONE[1] - 10.)
CHEEK_D, CHEEK_H = 6., 2.7
CATCH_Y = p.CY - 5.
CATCH_D = 10.
CATCH_T = 2.
CATCH_X = -2.7
CATCH_REACH = p.ENGAGE - p.LEFT
CATCH_TRAVEL = p.ENGAGE + p.JOINT
LOCATOR_W = 20.
LOCATOR_H = 2.7
LOCATOR_T = 2.5


def frame_positions():
    """Pairs of inside X coordinate and sign pointing toward the rack."""
    return ((p.LEFT, 1), (p.RIGHT, -1))


def key_x(inner, inward):
    return min(inner-inward*KEY_X, inner-inward*(KEY_X+KEY_W))


def _frame(body, inner, inward):
    outside = inner - inward*p.FRAME_W
    x = min(inner, outside)
    bottom = p.FOOT_Y
    top = p.BAR_Z
    top_bottom = top - RAIL_H
    back = p.D - p.BAR_D
    # The second loop (an open window in the finished frame) is an editable pocket.
    pad(body, "SideFrame", "YZ", x, (
        (bottom, 0), (bottom+p.FOOT, 0), (bottom+p.FOOT, p.FOOT_H),
        (p.D, p.FOOT_H), (p.D, top), (0, top), (0, p.FOOT_H),
        (bottom, p.FOOT_H)), p.FRAME_W)
    cut_box(body, "AirWindow", x, p.BAR_D, p.FOOT_H,
            p.FRAME_W, back-p.BAR_D, top_bottom-p.FOOT_H)

    for index, bar_y in enumerate(p.BAR_Y):
        label = ("Front", "Rear")[index]
        kx = key_x(inner, inward)
        ky = bar_y + KEY_Y + p.JOINT
        kw = KEY_W - 2*p.JOINT
        kd = KEY_D - 2*p.JOINT
        box(body, label+"ShearKey", kx+p.JOINT, ky, top, kw, kd, KEY_BASE_H)
        box(body, label+"GuideFlank", kx+p.JOINT, ky+kd-3, top+KEY_BASE_H,
            kw, 3, p.BAR_H-KEY_BASE_H-p.JOINT)
        root = top+KEY_BASE_H
        nose = p.RISE+NOSE_PLAY
        arm = ky+p.ROOT
        pad(body, label+"ReleaseKey", "YZ", kx+p.JOINT, (
            (arm+KEY_T, root), (arm+KEY_T, nose+2.3),
            (arm, nose+2.3), (ky-LOCK_TRAVEL, nose+.7),
            (ky-LOCK_TRAVEL, nose), (arm, nose),
            (arm, root+p.ROOT),
            (arm-.293*p.ROOT, root+.293*p.ROOT, ky, root)),
            kw)

    def xy_profile(points):
        return tuple(tuple(inner+inward*value if i%2 == 0 else value
                           for i, value in enumerate(point)) for point in points)

    for index, y in enumerate(CHEEK_Y):
        pad(body, ("Front", "Rear")[index]+"RackCheek", "XZ", y, xy_profile((
            (-2., top-2), (0, top-2), (-p.LEFT-p.SLIDE, p.RISE-3),
            (-p.LEFT-p.SLIDE, p.RISE+CHEEK_H), (-2., p.RISE+CHEEK_H))), CHEEK_D)

    nose = p.RISE+p.BASE+NOSE_PLAY
    blade = CATCH_X+CATCH_T
    pad(body, "RackReleaseCatch", "XZ", CATCH_Y, xy_profile((
        (CATCH_X, top), (blade+p.ROOT, top),
        (blade+.293*p.ROOT, top+.293*p.ROOT, blade, top+p.ROOT), (blade, nose),
        (CATCH_REACH, nose), (CATCH_REACH, nose+.8),
        (blade, nose+.8+CATCH_REACH-blade), (CATCH_X, nose+.8+CATCH_REACH-blade))),
        CATCH_D)


def _bar(body, y, front):
    box(body, "BearingBeam", p.LEFT-p.FRAME_W, y, p.BAR_Z, p.BRIDGE_W, p.BAR_D, p.BAR_H)
    for (inner, inward), label in zip(frame_positions(), ("Left", "Right")):
        cut_box(body, label+"KeySocket", key_x(inner, inward), y+KEY_Y, p.BAR_Z,
                KEY_W, KEY_D, p.BAR_H)

    edge = y if front else y+p.BAR_D
    direction = 1 if front else -1
    pad(body, "RackEndAbutment", "YZ", p.CX-LOCATOR_W/2, tuple(
        (edge+direction*offset, z) for offset, z in (
            (0., p.RISE-4.), (1., p.RISE-4.), (1., p.RISE-.5),
            (-p.SLIDE, p.RISE-.5), (-p.SLIDE, p.RISE+LOCATOR_H),
            (-p.SLIDE-LOCATOR_T, p.RISE+LOCATOR_H),
            (-p.SLIDE-LOCATOR_T, p.RISE-1.))), LOCATOR_W)


def build(bodies):
    """Populate the four supplied bridge bodies without changing placement."""
    for name, (inner, inward) in zip(("FrameLeft", "FrameRight"), frame_positions()):
        _frame(bodies[name], inner, inward)
    for name, y, front in zip(("BarFront", "BarRear"), p.BAR_Y, (True, False)):
        _bar(bodies[name], y, front)
