"""Removable honeycomb floor, with local Z increasing toward the rib bottoms."""

from math import sqrt


def _rectangle(x_min, x_max, y_min, y_max):
    return [(x_min, y_min), (x_max, y_min), (x_max, y_max), (x_min, y_max)]


def _field_centers(d):
    ribs = d.rib_centers
    return tuple((left + right) / 2 for left, right in zip(ribs, ribs[1:]))


def _row_offsets(d):
    pitch = d.hex_flats + d.web
    row_spacing = pitch * sqrt(3) / 2
    outer_band_edge = d.seats[0] - d.bearing_depth / 2
    end_row = (d.grid_border + outer_band_edge) / 2
    triple = (-pitch, 0, pitch)
    double = (-pitch / 2, pitch / 2)
    rows = [(end_row, triple)]
    rows.extend(
        (d.depth / 2 + row * row_spacing, double if row % 2 else triple)
        for row in range(-5, 6)
    )
    rows.append((d.depth - end_row, triple))
    return tuple((x_offset, y) for y, offsets in rows for x_offset in offsets)


def cells(d):
    """Return center points by field, ordered left to right in local X."""
    offsets = _row_offsets(d)
    return tuple(
        tuple((field_x + x_offset, y) for x_offset, y in offsets)
        for field_x in _field_centers(d)
    )


def hexagon(d, center):
    """Return the aperture vertices in local coordinates, with vertical flats."""
    x, y = center
    half_flats = d.hex_flats / 2
    radius = d.hex_flats / sqrt(3)
    return [
        (x, y - radius),
        (x + half_flats, y - radius / 2),
        (x + half_flats, y + radius / 2),
        (x, y + radius),
        (x - half_flats, y + radius / 2),
        (x - half_flats, y - radius / 2),
    ]


def _offset_expression(base, offset):
    if offset == 0:
        return base
    sign = "+" if offset > 0 else "-"
    return f"({base}) {sign} {abs(offset):.12g} mm"


def build(d, feature):
    feature(
        "GridPanelPad",
        [_rectangle(0, d.panel_width, 0, d.depth)],
        d.grid_thickness,
        x_expressions={(0, 1): "Sizing.PanelWidth", (0, 2): "Sizing.PanelWidth"},
    )

    edge = f"{d.rib_edge_offset:g} mm"
    lane_inset = d.margin - d.grid_clearance
    lane = _offset_expression("Sizing.ShoeWidth * 0.5 mm", lane_inset)
    rib_expressions = (
        edge, lane, "Sizing.PanelWidth / 2",
        f"Sizing.PanelWidth - ({lane})", f"Sizing.PanelWidth - {edge}",
    )
    loops = [hexagon(d, center) for center in _row_offsets(d)]
    fields = zip(_field_centers(d), rib_expressions, rib_expressions[1:])
    for field_index, (field_x, left_rib, right_rib) in enumerate(fields, 1):
        midpoint = f"(({left_rib}) + ({right_rib})) / 2"
        feature(
            f"HoneycombField{field_index}Pocket", loops, d.grid_thickness,
            pocket=True, x_placement=(field_x, midpoint),
        )

    half_rib = d.rib_width / 2
    start, end = d.rib_run
    ribs = [
        _rectangle(center - half_rib, center + half_rib, start, end)
        for center in d.rib_centers
    ]
    dimensions = {
        (rib_index, vertex_index): _offset_expression(base, x_offset)
        for rib_index, base in enumerate(rib_expressions)
        if rib_index > 0
        for vertex_index, x_offset in enumerate((-half_rib, half_rib, half_rib, -half_rib))
    }
    feature(
        "FloorRibsPad", ribs, d.rib_height,
        offset=d.grid_thickness, x_expressions=dimensions,
    )
