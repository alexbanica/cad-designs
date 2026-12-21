"""Side frame profiles in local Y/Z, with the extrusion toward the outer face."""

from math import hypot


def build(d, feature):
    top_bar_bottom = d.pitch - d.post
    tie_top = d.tie_lift + d.post
    mid_depth = d.depth / 2
    perimeter = [
        (0, 0), (d.foot, 0), (d.foot, d.tie_lift),
        (d.depth - d.foot, d.tie_lift), (d.depth - d.foot, 0),
        (d.depth, 0), (d.depth, d.pitch), (0, d.pitch),
    ]

    # Offset each diagonal centerline by half the web width normal to its slope.
    brace_slope = (top_bar_bottom - d.seat_top) / (mid_depth - d.foot)
    brace_vertical_offset = d.web / 2 * hypot(1, brace_slope)
    brace_lateral_offset = brace_vertical_offset / brace_slope
    front_opening = [
        (d.post, d.seat_top), (d.post, top_bar_bottom),
        (mid_depth - brace_lateral_offset, top_bar_bottom),
        (d.foot - brace_lateral_offset, d.seat_top),
    ]
    rear_opening = [(d.depth - y, z) for y, z in reversed(front_opening)]
    center_opening = [
        (d.foot, tie_top), (d.foot, d.seat_top - brace_vertical_offset),
        (mid_depth, top_bar_bottom - brace_vertical_offset),
        (d.depth - d.foot, d.seat_top - brace_vertical_offset),
        (d.depth - d.foot, tie_top),
    ]
    feature("BracedFrame", [perimeter, front_opening, rear_opening, center_opening], d.side)

    keys = []
    sockets = []
    for center in d.keys:
        near = center - d.key_y / 2
        far = center + d.key_y / 2
        key_top = d.pitch + d.key_z
        keys.append([
            (near, d.pitch), (far, d.pitch), (far, key_top - d.lead),
            (far - d.lead, key_top), (near + d.lead, key_top),
            (near, key_top - d.lead),
        ])
        sockets.append([
            (near - d.play, 0), (far + d.play, 0),
            (far + d.play, d.socket), (near - d.play, d.socket),
        ])
    feature("StackKeys", keys, d.key_x)
    feature("StackSockets", sockets, d.key_x + d.play, pocket=True)

    neck_half = d.neck / 2 + d.play
    head_half = d.rail / 2 + d.play
    neck_top = d.bottom + d.drop
    entry_top = d.entry + d.rail + d.play
    keyholes = []
    rebates = []
    for center in d.seats:
        keyholes.append([
            (center - neck_half, d.bottom), (center + neck_half, d.bottom),
            (center + neck_half, neck_top), (center + head_half, neck_top),
            (center + head_half, entry_top), (center - head_half, entry_top),
            (center - head_half, neck_top), (center - neck_half, neck_top),
        ])
        rebates.append([
            (center - head_half, d.bottom), (center + head_half, d.bottom),
            (center + head_half, entry_top), (center - head_half, entry_top),
        ])
    feature("RailKeyholes", keyholes, d.side, pocket=True)
    feature("RailHeadRebates", rebates, d.rebate, offset=d.side - d.rebate, pocket=True)
