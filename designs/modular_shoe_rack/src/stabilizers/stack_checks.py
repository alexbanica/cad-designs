"""Nominal accessory placement and support checks against native rack solids."""

from itertools import combinations
from math import cos, hypot, sin

import FreeCAD as App

from stabilizers.reference import rack_document

INTERFERENCE = 0.001


def translated(shape, z):
    result = shape.copy()
    result.translate(App.Vector(0, 0, z))
    return result


def require_clear(first, second, label):
    a, b = first.BoundBox, second.BoundBox
    # Zero thickness contacts are permitted. Only compute intersections that
    # can have nonzero volume.
    if min(a.XMax, b.XMax) <= max(a.XMin, b.XMin):
        return
    if min(a.YMax, b.YMax) <= max(a.YMin, b.YMin):
        return
    if min(a.ZMax, b.ZMax) <= max(a.ZMin, b.ZMin):
        return
    overlap = first.common(second).Volume
    if overlap > INTERFERENCE:
        raise ValueError(f"{label}: {overlap:.5f} mm³ interference")


def inspect_vertical_release(rack, level_parts, base_names):
    """Check centered level withdrawal with the interface clips removed."""
    for upper_name, shape in level_parts.items():
        initial = translated(shape, rack.pitch)
        for lower_name, obstacle in level_parts.items():
            if upper_name in base_names and lower_name in base_names:
                continue  # Covered by the base key and socket sweep.
            rise = obstacle.BoundBox.ZMax - initial.BoundBox.ZMin
            if rise <= 0:
                continue
            a, b = initial.BoundBox, obstacle.BoundBox
            if min(a.XMax, b.XMax) <= max(a.XMin, b.XMin):
                continue
            if min(a.YMax, b.YMax) <= max(a.YMin, b.YMin):
                continue
            for face in initial.Faces:
                domain = face.ParameterRange
                normal = face.normalAt((domain[0] + domain[1]) / 2,
                                       (domain[2] + domain[3]) / 2)
                if normal.z > 1e-8:
                    prism = face.extrude(App.Vector(0, 0, rise))
                    require_clear(prism, obstacle, f"unstacking {upper_name}/{lower_name}")
    return {"direction": "+Z", "interface_clips_removed": True}

def separated_level_clearances(rack, level_parts, base, clearances):
    """Bound non-mating adjacent-level kit clearances over seated XY play."""
    displacement = hypot(*clearances)
    reports = []
    for lower_name, lower in level_parts.items():
        for upper_name, upper in level_parts.items():
            if lower_name in base and upper_name in base:
                continue  # Validated separately as the original rack and its joints.
            translated_upper = translated(upper, rack.pitch)
            z_gap = translated_upper.BoundBox.ZMin - lower.BoundBox.ZMax
            if z_gap > 0.01:
                continue  # Seated XY motion cannot alter this Z separation.
            nominal, _, _ = lower.distToShape(translated_upper)
            panel_play = hypot(rack.grid_clearance, rack.rib_end_clearance) if (
                "GridFloor" in (lower_name, upper_name)
            ) else 0
            remaining = nominal - displacement - panel_play
            if remaining <= 0.01:
                raise ValueError(f"No adjacent-level play clearance bound for {lower_name}/{upper_name}")
            reports.append({"lower": lower_name, "upper": upper_name, "nominal_mm": nominal,
                            "conservative_gap_mm": remaining})
    return {"xy_displacement_mm": displacement, "overlapping_z_pairs": reports}

def inspect_nominal_stack(kit_width, accessories):
    """Check all nominal pairs via their separations in the full five-level stack."""
    with rack_document(kit_width) as (rack, reference):
        import validate as base_checks
        from floor_checks import inspect_floor

        names = ("FrameLeft", "FrameRight", "RailFront", "RailRear", "GridFloor")
        base = {name: reference.getObject(name).Shape for name in names}
        original = list(base.values())
        floors = inspect_floor(rack, original)
        joints = base_checks.joints(rack, original[:2], original[2:4])
        support = base_checks.stacking(rack, original)

        level_parts = {**base, **{k: v for k, v in accessories.items()
                                 if not k.startswith("StackClip")}}
        clips = {k: v for k, v in accessories.items() if k.startswith("StackClip")}
        levels = [
            {name: translated(shape, index * rack.pitch)
             for name, shape in (level_parts | (clips if index < 4 else {})).items()}
            for index in range(5)
        ]
        for index, parts in enumerate(levels):
            for (name_a, a), (name_b, b) in combinations(parts.items(), 2):
                if name_a not in base or name_b not in base:
                    require_clear(a, b, f"level {index + 1} {name_a}/{name_b}")
            for other_index, other in enumerate(levels[:index]):
                for name_a, a in parts.items():
                    for name_b, b in other.items():
                        if name_a not in base or name_b not in base:
                            require_clear(a, b, f"levels {index + 1}/{other_index + 1} {name_a}/{name_b}")

        footwear_paths = {}
        for name, length, width, height in rack.footwear:
            limit = (rack.depth + length) / 2
            left = rack.side + rack.margin + rack.shoe / 2
            for lane, center in enumerate((left, rack.width - left), start=1):
                sweep = base_checks.box(center - width / 2, -length, rack.sole,
                                        width, limit + length, height)
                for part_name, shape in accessories.items():
                    require_clear(sweep, shape, f"{name} lane {lane}/{part_name}")
                    require_clear(sweep, translated(shape, rack.pitch),
                                  f"{name} lane {lane}/upper {part_name}")
            footwear_paths[name] = {"lanes": 2, "sweep_y_mm": [-length, limit]}

        panel = base["GridFloor"].BoundBox
        panel_travel = base_checks.box(
            panel.XMin - rack.grid_clearance, panel.YMin - rack.rib_end_clearance, rack.rail_top,
            panel.XLength + 2 * rack.grid_clearance,
            panel.YLength + 2 * rack.rib_end_clearance, rack.grid_thickness,
        )
        for name, shape in accessories.items():
            require_clear(panel_travel, shape, f"seated panel travel/{name}")
            require_clear(translated(panel_travel, rack.pitch), shape,
                          f"seated upper panel travel/{name}")

        envelopes = []
        registration_bounds = []
        for count in range(1, 6):
            boxes = [shape.BoundBox for index, level in enumerate(levels[:count])
                     for name, shape in level.items()
                     if index != count - 1 or name not in clips]
            extent = [
                max(getattr(b, axis + "Max") for b in boxes)
                - min(getattr(b, axis + "Min") for b in boxes) for axis in "XYZ"
            ]
            if max(extent[:2]) >= 256:
                raise ValueError(f"{count} levels exceed the fitted footprint: {extent[:2]}")
            envelopes.append(extent)
            allowances = seated_registration_bounds(rack, boxes)
            xy = [size + 2 * (count - 1) * delta
                  for size, delta in zip(extent[:2], allowances["step_xy_mm"])]
            if max(xy) >= 256:
                raise ValueError(f"{count} levels exceed the fitted footprint with registration play: {xy}")
            registration_bounds.append({**allowances, "xy_upper_bound_mm": xy})

        clearances = [max(row["step_xy_mm"][axis] for row in registration_bounds)
                      for axis in (0, 1)]
        contact_box = invariant_contact_polygon(rack, base, clearances)
        return {"nominal_envelopes_mm": envelopes, "seated_registration_bounds": registration_bounds,
                "offset_invariant_contact_polygon_mm": contact_box,
                "non_mating_adjacent_level_clearances": separated_level_clearances(
                    rack, level_parts, base, clearances
                ),
                "subset_coverage": "Nominal pair clearance is inherited by every omission. "
                                   "Mass bounds allow independent inclusion and clip load assignment.",
                "base_joints": joints,
                "base_support": support, "base_floor": floors,
                "nominal_footwear_paths": footwear_paths,
                "centered_level_withdrawal": inspect_vertical_release(rack, level_parts, base),
                "positive_contact_mass_bounds_mm": support_margins(
                    rack, level_parts, clips, support["supports"], contact_box, clearances
                )}


def seated_registration_bounds(rack, boxes):
    """Bound seated XY translation and yaw using four full-section key corners."""
    # The four outer key corners are constrained by opposed socket walls.
    # An inverse rotation has an admissible X translation only if
    # y_arm*sin(yaw) <= play + x_arm*(1-cos(yaw)). The same Y bound
    # follows from the opposed front and rear socket walls.
    x_arm = rack.width / 2 - (rack.side - rack.key_x)
    y_arm = rack.depth / 2 - rack.key_center + rack.key_y / 2
    yaw_limit = 0.003
    sin_limit = sin(yaw_limit)
    cosine_loss = 1 - cos(yaw_limit)
    if y_arm * sin_limit <= rack.play + x_arm * cosine_loss:
        raise ValueError("The yaw bound is not excluded by the reference sockets")
    x_reach = max(max(abs(box.XMin - rack.width / 2),
                      abs(box.XMax - rack.width / 2)) for box in boxes)
    y_reach = max(max(abs(box.YMin - rack.depth / 2),
                      abs(box.YMax - rack.depth / 2)) for box in boxes)
    dx = rack.play + (x_arm + x_reach) * cosine_loss + max(0, y_reach - y_arm) * sin_limit
    dy = rack.play + (y_arm + y_reach) * cosine_loss + max(0, x_reach - x_arm) * sin_limit
    # These are inverse per-interface displacements. Apply one extra angular
    # bound when expressing the accumulated motion in the lowest rack axes.
    stack_yaw = 4 * yaw_limit
    return {"yaw_rad_per_interface": yaw_limit,
            "step_xy_mm": [dx + dy * sin(stack_yaw), dy + dx * sin(stack_yaw)]}

def invariant_contact_polygon(rack, base, clearances):
    """Prove four support points remain in native lands after seated registration."""
    from validate import box

    dx, dy = (distance + 0.01 for distance in clearances)
    x_ranges = [(0.01, 2 * dx), (rack.width - 2 * dx, rack.width - 0.01)]
    y_ranges = [(0.01, 2 * dy), (rack.depth - 2 * dy, rack.depth - 0.01)]
    for name, (x0, x1) in zip(("FrameLeft", "FrameRight"), x_ranges):
        for y0, y1 in y_ranges:
            for z in (0.0, rack.pitch - 0.25):
                gauge = box(x0, y0, z, x1 - x0, y1 - y0, 0.25)
                if abs(base[name].common(gauge).Volume - gauge.Volume) > 1e-6:
                    raise ValueError(f"{name} lost an invariant registration contact patch")
    return [(dx, dy), (rack.width - dx, dy),
            (rack.width - dx, rack.depth - dy), (dx, rack.depth - dy)]



def support_margins(rack, level_parts, clips, supports, invariant_polygon, step_xy):
    """Minimize the signed moment over independent accessory inclusion choices."""
    def material(shape):
        center = shape.Solids[0].CenterOfMass
        return shape.Volume * 0.00124, center.x, center.y

    mandatory = [material(shape) for name, shape in level_parts.items()
                 if not name.startswith(("RailLock", "RearStabilizer"))]
    families = [
        [material(shape) for name, shape in level_parts.items() if name.startswith(prefix)]
        for prefix in ("RailLock", "RearStabilizer")
    ]
    families.append([material(shape) for shape in clips.values()])

    result = []
    left = rack.side + rack.margin + rack.shoe / 2
    right = rack.width - left
    for count in range(1, len(supports) + 1):
        for index, support in enumerate(supports[:count]):
            levels = count - index
            polygon = invariant_polygon if index else support["polygon_mm"]
            cumulative_displacement = (levels - 1 + (index > 0)) * hypot(*step_xy) + rack.play
            loads = {
                "empty": [], "paired": [left, right] * levels,
                "left": [left] * levels, "right": [right] * levels,
                "top_left": [left], "top_right": [right], "top_pair": [left, right],
            }
            margins = {}
            for case, xs in loads.items():
                points = mandatory * levels + [(500, x, rack.depth / 2) for x in xs]
                bounds = []
                for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
                    def moment(items):
                        return sum(m * ((bx - ax) * (y - ay) - (by - ay) * (x - ax))
                                   / hypot(bx - ax, by - ay) for m, x, y in items)

                    # At an interface, assign the straddling clip mass wholly
                    # to either level as a conservative bound.
                    copies = (levels, levels, levels - 1 + (index > 0))
                    lower = moment(points) + sum(
                        number * sum(min(0, moment([item])) for item in family)
                        for family, number in zip(families, copies)
                    )
                    upper_mass = sum(m for m, _, _ in points) + sum(
                        number * sum(m for m, _, _ in family)
                        for family, number in zip(families, copies)
                    )
                    bounds.append(lower / upper_mass)
                margins[case] = min(bounds) - cumulative_displacement
                if margins[case] <= 0:
                    raise ValueError(f"Unstable support bound: {count} levels, interface {index}, {case}")
            result.append({"levels": count, "interface": index, "margins_mm": margins})
    return result
