"""One-piece rear brace with two integral pairs of post bearings."""

import FreeCAD as App

from stabilizers.profiles import add_profile

from stabilizers.parameters import (
    BRACE_GRIP_HEIGHT as GRIP_HEIGHT,
    BRACE_SIDE_CLEARANCE as SIDE_CLEARANCE,
    BRACE_REAR_CLEARANCE as REAR_CLEARANCE,
    BRACE_LATCH_AXIAL_CLEARANCE as LATCH_AXIAL_CLEARANCE,
    BRACE_INNER_ARM_THICKNESS as INNER_ARM_THICKNESS,
    BRACE_SPRING_WALL as SPRING_WALL,
    BRACE_LATCH_OVERLAP as LATCH_OVERLAP,
    BRACE_LATCH_LEAD_LENGTH as LATCH_LEAD_LENGTH,
    BRACE_LATCH_LEAD_TO_TIP as LATCH_LEAD_TO_TIP,
    BRACE_TAB_TAPER_LENGTH as TAB_TAPER_LENGTH,
    BRACE_INNER_LEAD_LENGTH as INNER_LEAD_LENGTH,
    BRACE_INNER_LEAD_RELIEF as INNER_LEAD_RELIEF,
    BRACE_STOP_WIDTH_INSET as STOP_WIDTH_INSET,
    BRACE_PAD_ROOT_OVERLAP as PAD_ROOT_OVERLAP,
    BRACE_SPRING_ROOT_OVERLAP as SPRING_ROOT_OVERLAP,
    BRACE_GUSSET_BOTTOM_Z as GUSSET_BOTTOM_Z,
    BRACE_GUSSET_RUN as GUSSET_RUN,
    BRACE_TIE_GRIP_START as TIE_GRIP_START,
    BRACE_TIE_GRIP_END as TIE_GRIP_END,
    BRACE_TIE_GRIP_GAP as TIE_GRIP_GAP,
    BRACE_TIE_GRIP_LIP as TIE_GRIP_LIP,
    BRACE_TIE_GRIP_LIP_HEIGHT as TIE_GRIP_LIP_HEIGHT,
    BRACE_TIE_WING_TOE_Y as TIE_WING_TOE_Y,
    BRACE_TIE_WING_SLOPE_Y as TIE_WING_SLOPE_Y,
    BRACE_TIE_WING_LOW_Z as TIE_WING_LOW_Z,
    BRACE_TIE_WING_HIGH_Z as TIE_WING_HIGH_Z,
    BRACE_TIE_WING_WALL as TIE_WING_WALL,
    BRACE_TIE_WING_JOIN as TIE_WING_JOIN,
)


def _mirror_x(points, width):
    return [(width - x, y) for x, y in points]


def _width_expressions(points, first, width):
    return {
        f"X{index + 1}": f"Sizing.OverallWidth + ({x - width:g} mm)"
        for index, (x, _) in enumerate(points) if index >= first
    }


def _grip_profile(rack, kit):
    """U-shaped channel, with a square return and a cam on its outer arm."""
    post_front = rack.depth - rack.post
    spring_inside = -SIDE_CLEARANCE
    spring_outside = spring_inside - SPRING_WALL
    latch_back = post_front - LATCH_AXIAL_CLEARANCE
    tab_front = latch_back - LATCH_LEAD_LENGTH
    inner_face = rack.side + SIDE_CLEARANCE
    inner_mouth = latch_back - INNER_LEAD_RELIEF
    root = kit.brace_span_y + PAD_ROOT_OVERLAP
    relief_end = kit.brace_span_y + SPRING_ROOT_OVERLAP
    rear_stop = rack.depth + REAR_CLEARANCE
    return [
        (spring_outside, root),
        (spring_outside, latch_back + TAB_TAPER_LENGTH),
        (-kit.exterior_projection, latch_back),
        (-kit.exterior_projection, tab_front),
        (spring_inside, tab_front),
        (LATCH_OVERLAP, tab_front + LATCH_LEAD_TO_TIP),
        (LATCH_OVERLAP, latch_back),
        (spring_inside, latch_back),
        (spring_inside, relief_end),
        (STOP_WIDTH_INSET, relief_end),
        (STOP_WIDTH_INSET, rear_stop),
        (inner_face, rear_stop),
        (inner_face, inner_mouth + INNER_LEAD_LENGTH),
        (inner_face + INNER_LEAD_RELIEF, inner_mouth),
        (inner_face + INNER_ARM_THICKNESS, inner_mouth),
        (inner_face + INNER_ARM_THICKNESS, root),
    ]


def build(body, rack, kit):
    """Build in rack coordinates. Put the Y-max rear face on the print bed."""
    outer = -kit.exterior_projection
    inside = rack.side + SIDE_CLEARANCE + INNER_ARM_THICKNESS
    grip_bottom = min(kit.brace_grip_heights) - GRIP_HEIGHT / 2
    span_top = kit.brace_span_z + kit.brace_span_height
    left_outline = [
        (outer, span_top), (outer, grip_bottom), (inside, grip_bottom),
        (inside, GUSSET_BOTTOM_Z), (inside + GUSSET_RUN, kit.brace_span_z),
    ]
    # The descending post spines and triangular reinforcements share the beam's
    # rear face, giving the printed body one connected initial footprint.
    outline = left_outline + _mirror_x(left_outline[::-1], rack.width)
    rear_face = kit.brace_span_y + kit.brace_span_depth
    xz_plane = App.Placement(App.Vector(0, rear_face, 0),
                             App.Rotation(App.Vector(1, 0, 0), 90))
    add_profile(body, "BracedRearSpan", [outline], kit.brace_span_depth, xz_plane,
                expressions=_width_expressions(outline, len(left_outline), rack.width))

    left_grip = _grip_profile(rack, kit)
    right_grip = _mirror_x(left_grip, rack.width)
    right_expressions = _width_expressions(right_grip, 0, rack.width)
    for index, center in enumerate(kit.brace_grip_heights, start=1):
        grip_plane = App.Placement(App.Vector(0, 0, center - GRIP_HEIGHT / 2),
                                   App.Rotation())
        add_profile(body, f"PostGripL{index}", [left_grip], GRIP_HEIGHT, grip_plane)
        add_profile(body, f"PostGripR{index}", [right_grip], GRIP_HEIGHT, grip_plane,
                    expressions=right_expressions)
    _add_axial_grips(body, rack, kit)


def _add_axial_grips(body, rack, kit):
    """Trap the top tie away from both the feet and the corner clip."""
    outside = -kit.exterior_projection
    wing_inner = outside + TIE_WING_WALL
    wing_root_y = kit.brace_span_y + PAD_ROOT_OVERLAP
    upper_inner = rack.pitch + TIE_GRIP_GAP
    lower_inner = rack.pitch - rack.post - TIE_GRIP_GAP
    wing = [
        (TIE_GRIP_START, lower_inner - TIE_GRIP_LIP_HEIGHT),
        (TIE_WING_TOE_Y, lower_inner - TIE_GRIP_LIP_HEIGHT),
        (TIE_WING_SLOPE_Y, TIE_WING_LOW_Z),
        (wing_root_y, TIE_WING_LOW_Z),
        (wing_root_y, TIE_WING_HIGH_Z),
        (TIE_WING_SLOPE_Y, TIE_WING_HIGH_Z),
        (TIE_WING_TOE_Y, upper_inner + TIE_GRIP_LIP_HEIGHT),
        (TIE_GRIP_START, upper_inner + TIE_GRIP_LIP_HEIGHT),
    ]
    orientation = App.Rotation(App.Vector(0, 1, 0), App.Vector(0, 0, 1),
                               App.Vector(1, 0, 0), "ZXY")
    for right in (False, True):
        side = "Right" if right else "Left"

        def pad(name, polygon, start, end):
            x = rack.width - end if right else start
            placement = App.Placement(App.Vector(x, 0, 0), orientation)
            feature = add_profile(body, side + name, [polygon], end - start, placement)
            if right:
                feature.Profile[0].setExpression("Placement.Base.x",
                                                 f"Sizing.OverallWidth - ({end:g} mm)")
                body.Document.recompute()
            return feature

        pad("TieReleaseWing", wing, outside, wing_inner)
        for label, z in (("Lower", lower_inner - TIE_GRIP_LIP_HEIGHT),
                         ("Upper", upper_inner)):
            lip = [(TIE_GRIP_START, z), (TIE_GRIP_END, z),
                   (TIE_GRIP_END, z + TIE_GRIP_LIP_HEIGHT),
                   (TIE_GRIP_START, z + TIE_GRIP_LIP_HEIGHT)]
            pad(label + "TieJaw", lip, wing_inner - TIE_WING_JOIN, TIE_GRIP_LIP)
