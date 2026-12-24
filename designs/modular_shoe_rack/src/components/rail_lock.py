"""Snap-retained rail lift stop in the compact rack's existing end block."""

import FreeCAD as App

from stabilizers.profiles import add_profile


from stabilizers.parameters import (
    LOCK_BACKPLATE_BOTTOM as BACKPLATE_BOTTOM,
    LOCK_SPRING_ROOT_BOTTOM as SPRING_ROOT_BOTTOM,
    LOCK_SPRING_BOTTOM as SPRING_BOTTOM,
    LOCK_SPRING_WIDTH as SPRING_WIDTH,
    LOCK_CATCH_HEIGHT as CATCH_HEIGHT,
    LOCK_CATCH_SIDE_CLEARANCE as CATCH_SIDE_CLEARANCE,
    LOCK_CATCH_AXIAL_CLEARANCE as CATCH_AXIAL_CLEARANCE,
    LOCK_CATCH_RETURN_OVERLAP as CATCH_RETURN_OVERLAP,
    LOCK_CATCH_RAMP_RUN as CATCH_RAMP_RUN,
    LOCK_CATCH_INNER_PROJECTION as CATCH_INNER_PROJECTION,
    LOCK_RELEASE_TAB_WIDTH as RELEASE_TAB_WIDTH,
    LOCK_DEPTH_STOP_SIDE_CLEARANCE as DEPTH_STOP_SIDE_CLEARANCE,
)


def build(body, rack, kit, corner):
    """Place the lock with its bearing tongue over the seated rail head."""
    rear = corner[0] == "R"
    right = corner[1] == "R"
    toward_center = -1 if rear != right else 1
    half_opening = rack.rail / 2 + rack.play
    half_tongue = half_opening - kit.lock_opening_gap
    tongue_bottom = rack.rail_top + kit.lock_head_gap
    tongue_top = tongue_bottom + kit.lock_tongue_height
    outer_top = tongue_bottom + kit.lock_outer_top_offset
    stop_bottom = SPRING_ROOT_BOTTOM
    plate_inside = -kit.lock_head_gap
    plate_exterior = -kit.exterior_projection
    near_edge = rack.foot - rack.seats[0]
    arm_near = near_edge + CATCH_SIDE_CLEARANCE
    arm_far = arm_near + SPRING_WIDTH
    tab_top = SPRING_BOTTOM + CATCH_HEIGHT

    yz_rotation = App.Rotation(App.Vector(0, 1, 0), App.Vector(0, 0, 1),
                               App.Vector(1, 0, 0), "ZXY")

    def side_pad(name, vertices, start, end):
        plane = App.Placement(App.Vector(start, 0, 0), yz_rotation)
        outline = [(toward_center * y, z) for y, z in vertices]
        return add_profile(body, name, [outline], end - start, plane)

    side_pad("BackplateAndSpring", [
        (-half_tongue, BACKPLATE_BOTTOM), (half_tongue, BACKPLATE_BOTTOM),
        (half_tongue, stop_bottom), (arm_near, stop_bottom),
        (arm_near, tab_top), (arm_near - RELEASE_TAB_WIDTH, tab_top),
        (arm_near - RELEASE_TAB_WIDTH, SPRING_BOTTOM), (arm_far, SPRING_BOTTOM),
        (arm_far, outer_top), (-half_tongue, outer_top),
    ], plate_exterior, plate_inside)

    side_pad("LiftStopTongue", [
        (-half_tongue, tongue_bottom), (half_tongue, tongue_bottom),
        (half_tongue, tongue_top), (-half_tongue, tongue_top),
    ], plate_inside, rack.side - kit.lock_tongue_inset)

    # The straight keyhole has no internal axial stop above the seated head.
    # The outside end-block face registers the tongue inside the frame.
    stop_near = half_opening + DEPTH_STOP_SIDE_CLEARANCE
    side_pad("InsertionDepthStop", [
        (stop_near, stop_bottom), (arm_near, stop_bottom),
        (arm_near, outer_top), (stop_near, outer_top),
    ], plate_inside, 0.0)

    # The catch enters the opening below the grid ribs. The return reaches
    # behind the block while the ramp opens the spring toward rack center.
    shoulder = rack.side + CATCH_AXIAL_CLEARANCE
    nose = rack.side + CATCH_INNER_PROJECTION
    return_edge = near_edge - CATCH_RETURN_OVERLAP
    hook = [
        (plate_inside, arm_near), (shoulder, arm_near), (shoulder, return_edge),
        (nose - CATCH_RAMP_RUN, return_edge), (nose, arm_near),
        (nose, arm_far), (plate_inside, arm_far),
    ]
    add_profile(body, "PositiveReturnCatch",
                [[(x, toward_center * y) for x, y in hook]], CATCH_HEIGHT,
                App.Placement(App.Vector(0, 0, SPRING_BOTTOM), App.Rotation()))

    seat_y = rack.seats[int(rear)]
    angle = 180 if right else 0
    body.Placement = App.Placement(
        App.Vector(rack.width if right else 0, seat_y, 0),
        App.Rotation(App.Vector(0, 0, 1), angle),
    )
    if right:
        body.setExpression("Placement.Base.x", "Sizing.OverallWidth")
