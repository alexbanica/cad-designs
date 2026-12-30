"""Handed rail clips, dimensioned from the qualified hub profile."""

from math import sqrt

import parameters as p
from components.features import box, pad, pocket

SHOE_X = p.profile(*p.PROFILES[0])["stop_x"]
SHOE_END = p.ARM_X + p.ARM_W + 2
SHOE_FRONT = p.SLIDE
RAIL_TOP = max(z for _, z in p.RAIL)
SHOE_TOP = RAIL_TOP + 1.5
ARM_FLEX_ROOT = SHOE_TOP + p.ROOT
SPRING_T = 1.5
PAD_T = 1.
TOOTH_BOTTOM = RAIL_TOP - p.ENGAGE
PAD_LENGTH = 3.


def clip_x(left, x, width):
    """Minimum X of an interval, mirrored for the right clip."""
    return x if left else p.W - x - width


def arm_profile(profile):
    inside = profile["arm_y"]
    front = inside - p.ARM_T
    underside = profile["underside"]
    root_front = front - p.ROOT
    diagonal = p.ROOT / sqrt(2)
    return (
        (root_front, SHOE_TOP),
        (root_front + diagonal, ARM_FLEX_ROOT - diagonal, front, ARM_FLEX_ROOT),
        (front, underside + p.NOSE + p.HOOK),
        (inside, underside + p.NOSE + p.HOOK),
        (inside + p.HOOK, underside + p.NOSE),
        (inside + p.HOOK, underside),
        (inside, underside),
        (inside, SHOE_TOP),
    )


def shoe_profile(inside):
    bottom = p.BASE + p.SLIDE
    ceiling = RAIL_TOP + p.SLIDE
    (front_base, _), (back_base, _), (back_top, _), (front_top, _) = p.RAIL
    slope = (front_base - front_top) / (RAIL_TOP - p.BASE)
    return (
        (SHOE_FRONT, bottom),
        (front_base - slope * p.SLIDE - p.SLIDE, bottom),
        (front_top - slope * p.SLIDE - p.SLIDE, ceiling),
        (back_top + slope * p.SLIDE + p.SLIDE, ceiling),
        (back_base + slope * p.SLIDE + p.SLIDE, bottom),
        (inside, bottom),
        (inside, SHOE_TOP),
        (SHOE_FRONT, SHOE_TOP),
    )


def build(bodies, alternate):
    profile = p.profile(*p.PROFILES[-1 if alternate else 0])
    shift = profile["shift"]
    inside = profile["arm_y"]
    tooth = p.TOOTH_X + shift
    stop = profile["stop_x"]
    stop_front = p.WALL_Y - p.FACE - p.END_D
    spring_x = SHOE_END + shift - PAD_LENGTH
    spring_width = tooth + p.TOOTH_W + PAD_LENGTH - spring_x

    for left, side in ((True, "Left"), (False, "Right")):
        body = bodies["Clip" + side]

        def x(origin, width):
            return clip_x(left, origin, width)

        def solid(name, origin, y, z, width, depth, height):
            return box(body, side + name, x(origin, width), y, z, width, depth, height)

        shoe_width = SHOE_END - SHOE_X
        pad(body, side + "CapturedShoe", "YZ", x(SHOE_X + shift, shoe_width),
            shoe_profile(inside), shoe_width)
        solid("StopLink", stop, inside - p.ARM_T, p.BASE,
              p.END_T, stop_front - inside + p.ARM_T, p.END_H)
        solid("HubEndStop", stop, stop_front, p.BASE, p.END_T, p.END_D, p.END_H)
        pad(body, side + "HubFlexArm", "YZ", x(p.ARM_X + shift, p.ARM_W),
            arm_profile(profile), p.ARM_W)
        solid("IndexSpring", spring_x, p.TOOTH_Y, SHOE_TOP,
              spring_width, p.TOOTH_D, SPRING_T)
        # A four-sided lead-in guides the sprung tooth. The upper, parallel
        # faces bear directly against the pocket when locked.
        lo = x(tooth - p.SLIDE, p.LAND_W)
        hi = lo + p.LAND_W
        lead = TOOTH_BOTTOM + p.LEAD_H
        pad(body, side + "IndexTooth", "XZ", p.LAND_Y, (
            (lo, SHOE_TOP), (lo, lead), (lo+p.SLIDE, TOOTH_BOTTOM),
            (hi-p.SLIDE, TOOTH_BOTTOM), (hi, lead), (hi, SHOE_TOP)), p.LAND_D)
        for label, edge, sign in (("Front", p.LAND_Y, 1),
                                  ("Rear", p.LAND_Y+p.LAND_D, -1)):
            pocket(body, side + label + "ToothLead", "YZ", lo, (
                (edge, TOOTH_BOTTOM), (edge+sign*p.SLIDE, TOOTH_BOTTOM),
                (edge, lead)), p.LAND_W)
        solid("ReleaseTab", tooth + p.TOOTH_W, p.TOOTH_Y, SHOE_TOP + SPRING_T,
              PAD_LENGTH, p.TOOTH_D, PAD_T)
