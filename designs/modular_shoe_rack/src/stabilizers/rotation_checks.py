"""Native angular sweeps about the rack's actual rail seats and shoulders."""

from math import asin, atan2, cos, degrees, pi, radians, sin

import FreeCAD as App
import Part

from stabilizers.fit_checks import (
    FRAMES,
    INTERFERENCE_MM3,
    KERNEL_TOL_MM,
    LENGTH_TOL_MM,
    SWEEP_VOLUME_TOL_MM3,
    _bounds,
    _intersection,
    _overlap,
    _translated,
)


def _bearing(lower, upper, z):
    def flat_faces(shape):
        for face in shape.Faces:
            low, high = _bounds(face)[2]
            if max(abs(low - z), abs(high - z)) <= KERNEL_TOL_MM:
                yield face

    top = list(flat_faces(upper))
    return [patch for face in flat_faces(lower) for other in top
            for patch in face.common(other).Faces]


def _points(faces):
    return [vertex.Point for face in faces for vertex in face.Vertexes]


def _xyz(point):
    return [point.x, point.y, point.z]


def _rotated(shape, pivot, axis, angle):
    result = shape.copy()
    result.rotate(pivot, axis, angle)
    return result


def _trim_polygon(points, distances, sign):
    trimmed = []
    for first, last, start, end in zip(points, points[1:] + points[:1],
                                       distances, distances[1:] + distances[:1]):
        if sign * start >= 0:
            trimmed.append(first)
        if start * end < 0:
            trimmed.append(first + (last - first) * (start / (start - end)))
    return trimmed


def _angular_patches(face, pivot, axis):
    """Split where the face is tangent to the rotation trajectories."""
    if not isinstance(face.Surface, Part.Plane):
        raise ValueError("Angular sweep requires planar mating geometry")
    normal = face.normalAt(0, 0)

    def signed_velocity(point):
        value = axis.cross(point - pivot).dot(normal)
        return value if abs(value) > KERNEL_TOL_MM else 0.0

    distances = [signed_velocity(vertex.Point) for vertex in face.Vertexes]
    if min(distances) >= 0 or max(distances) <= 0:
        return [face] if any(distances) else []

    # For straight planar edges, the native tessellation is an exact planar
    # subdivision up to CAD tolerance. Check before using its triangles.
    for edge in face.Edges:
        vertices = edge.Vertexes
        if len(vertices) != 2 or abs((vertices[0].Point - vertices[1].Point).Length
                                     - edge.Length) > KERNEL_TOL_MM:
            raise ValueError("Mixed angular sweep has a non-straight face edge")
    vertices, triangles = face.tessellate(KERNEL_TOL_MM * 10)
    patches = []
    for triangle in triangles:
        points = [vertices[index] for index in triangle]
        distances = [signed_velocity(point) for point in points]
        for sign in (-1, 1):
            if max(sign * value for value in distances) <= 0:
                continue
            polygon = _trim_polygon(points, distances, sign)
            if len(polygon) >= 3:
                patches.append(Part.Face(Part.makePolygon(polygon + [polygon[0]])))
    if abs(sum(patch.Area for patch in patches) - face.Area) > LENGTH_TOL_MM ** 2:
        raise ValueError("Angular patch subdivision did not preserve the native face area")
    return patches


def _arc_bounds(face, pivot, axis, axis_index, limit):
    """Enclose the entire rotation of every point of a planar polygon."""
    # Pad profiles have straight edges. Retain the general displacement
    # bound if future features introduce curved edges.
    for edge in face.Edges:
        vertices = edge.Vertexes
        if len(vertices) != 2 or abs((vertices[0].Point - vertices[1].Point).Length
                                     - edge.Length) > KERNEL_TOL_MM:
            box = _bounds(face)
            radius = sum(max(abs(low - origin), abs(high - origin)) ** 2
                         for origin, (low, high) in zip(pivot, box)) ** 0.5
            offset = radius * radians(limit)
            return tuple((low - offset, high + offset) if index != axis_index else (low, high)
                         for index, (low, high) in enumerate(box))
    angle = radians(limit)
    samples = [[], [], []]
    origin = tuple(pivot)
    for vertex in face.Vertexes:
        delta = vertex.Point - pivot
        tangent = tuple(axis.cross(delta))
        radial = tuple(delta)
        original = tuple(vertex.Point)
        for index in range(3):
            if index == axis_index:
                samples[index].append(original[index])
            else:
                a, b = radial[index], tangent[index]
                critical = atan2(b, a)
                angles = [0.0, angle] + [critical + shift * pi for shift in (-1, 0, 1, 2)
                                         if 0 < critical + shift * pi < angle]
                samples[index].extend(origin[index] + a * cos(value) + b * sin(value)
                                      for value in angles)
    return tuple((min(values) - KERNEL_TOL_MM, max(values) + KERNEL_TOL_MM)
                 for values in samples)


def _candidates(movers, fixed, pivot, axis, axis_index, limit):
    constraints = [(name, shape, _bounds(shape)) for name, shape in fixed.items()]
    for moving_name, member in movers.items():
        for face in member.Faces:
            box = _arc_bounds(face, pivot, axis, axis_index, limit)
            neighbors = [(name, shape, bounds) for name, shape, bounds in constraints
                         if _overlap(box, bounds)]
            if neighbors:
                for patch in _angular_patches(face, pivot, axis):
                    yield moving_name, patch, neighbors


def _sweep_hit(candidates, pivot, axis, angle):
    """Find positive overlap with the continuous native boundary sweep."""
    for moving_name, patch, neighbors in candidates:
        swept = patch.revolve(pivot, axis, angle)
        if not swept.Solids or not swept.isValid():
            raise ValueError(f"Native revolution failed for {moving_name} at {angle:g} degrees")
        swept_bounds = _bounds(swept)
        for fixed_name, fixed, bounds in neighbors:
            if _overlap(swept_bounds, bounds):
                contact = swept.common(fixed)
                if contact.Volume > SWEEP_VOLUME_TOL_MM3:
                    return moving_name, fixed_name, contact.Solids[0].CenterOfMass
    return None


def _pose_hit(movers, fixed, pivot, axis, angle):
    for moving_name, shape in movers.items():
        moving = _rotated(shape, pivot, axis, angle)
        for fixed_name, obstacle in fixed.items():
            if not _overlap(_bounds(moving), _bounds(obstacle)):
                continue
            if len(moving.Faces) > 160:
                moving_bounds = _bounds(moving)
                start = App.Vector(*(low for low, _ in moving_bounds))
                box = Part.makeBox(*(high - low for low, high in moving_bounds), start)
                obstacle = obstacle.common(box)
                if obstacle.Volume <= SWEEP_VOLUME_TOL_MM3:
                    continue
            common = moving.common(obstacle)
            if common.Volume > SWEEP_VOLUME_TOL_MM3:
                return moving_name, fixed_name, common.Solids[0].CenterOfMass
    return None


def _first_contact(movers, fixed, pivot, axis, axis_index, limit, tolerance, witness):
    initial = []
    for moving_name, moving in movers.items():
        for fixed_name, obstacle in fixed.items():
            overlap = _intersection(moving, obstacle)
            if overlap > INTERFERENCE_MM3:
                initial.append([moving_name, fixed_name, overlap])
    if initial:
        return {"initial_interference_mm3": initial, "unresolved": "Interference at the seated pose"}
    try:
        # A colliding endpoint gives an upper bound even if overlap is
        # non-monotone. The continuous sweep below the trial bracket still
        # decides whether an earlier collision could have been missed.
        lower, upper = 0.0, limit
        contact = _pose_hit(movers, fixed, pivot, axis, upper)
        if contact:
            while upper - lower > tolerance:
                middle = (upper + lower) / 2
                earlier = _pose_hit(movers, fixed, pivot, axis, middle)
                if earlier is None:
                    lower = middle
                else:
                    contact, upper = earlier, middle
            candidates = tuple(_candidates(movers, fixed, pivot, axis, axis_index, upper))
            earlier = _sweep_hit(candidates, pivot, axis, lower) if lower > 0 else None
            if earlier:
                contact, upper, lower = earlier, lower, 0.0
        else:
            candidates = tuple(_candidates(movers, fixed, pivot, axis, axis_index, limit))
            contact = _sweep_hit(candidates, pivot, axis, limit)
            if contact is None:
                return {"clear_through_deg": limit, "swept_face_patches": len(candidates)}
        while upper - lower > tolerance:
            middle = (lower + upper) / 2
            earlier = _sweep_hit(candidates, pivot, axis, middle)
            if earlier is None:
                lower = middle
            else:
                contact, upper = earlier, middle
        moving_name, fixed_name, point = contact
        moving, obstacle = movers[moving_name], fixed[fixed_name]
        after = upper + 2 * tolerance
        rotation = App.Rotation(axis, upper)
        moved_witness = pivot + rotation.multVec(witness - pivot)
        after_overlap = _intersection(_rotated(moving, pivot, axis, after), obstacle)
        return {
            "contact_interval_deg": [lower, upper],
            "moving": moving_name,
            "fixed": fixed_name,
            "swept_intersection_witness_mm": _xyz(point),
            "bearing_point_upper_bound_lift_mm": moved_witness.z - witness.z,
            "before_interference_mm3": _intersection(
                _rotated(moving, pivot, axis, lower), obstacle
            ),
            "after_angle_deg": after,
            "after_interference_mm3": after_overlap,
            "post_contact_interference_observed": after_overlap > SWEEP_VOLUME_TOL_MM3,
            "swept_face_patches": len(candidates),
        }
    except (Part.OCCError, RuntimeError, ValueError) as error:
        return {"unresolved": str(error)}


def _combined_stop(bare, accessory):
    """Combine the same motion against two disjoint obstacle inventories."""
    for case in (bare, accessory):
        if "unresolved" in case:
            return {"unresolved": case["unresolved"]}
    hits = [case for case in (bare, accessory) if "contact_interval_deg" in case]
    if not hits:
        return {"clear_through_deg": min(bare["clear_through_deg"], accessory["clear_through_deg"])}
    earliest = min(hits, key=lambda case: case["contact_interval_deg"][1])
    lower = min(case["contact_interval_deg"][0] for case in hits)
    return earliest | {"contact_interval_deg": [lower, earliest["contact_interval_deg"][1]]}


def _comparison(movers, bare, additions, axis_index, sign, pivot, witness, lift):
    axis = App.Vector(*[sign if index == axis_index else 0 for index in range(3)])
    radius = axis.cross(witness - pivot).Length
    if radius <= lift:
        raise ValueError("Bearing witness too close to the pivot")
    limit = degrees(asin(lift / radius))
    tolerance = degrees(LENGTH_TOL_MM / (4 * radius))
    bare_case = _first_contact(movers, bare, pivot, axis, axis_index, limit, tolerance, witness)
    added_case = _first_contact(movers, additions, pivot, axis, axis_index, limit, tolerance, witness)
    fitted_case = _combined_stop(bare_case, added_case)
    bare_lower = bare_case.get("contact_interval_deg", [bare_case.get("clear_through_deg")])[0]
    fitted_range = fitted_case.get("contact_interval_deg")
    reduction = bare_lower - fitted_range[1] if bare_lower is not None and fitted_range else None
    return {
        "pivot_mm": _xyz(pivot), "axis": _xyz(axis), "witness_mm": _xyz(witness),
        "witness_radius_mm": radius, "angular_resolution_deg": tolerance,
        "bare": bare_case, "accessory_only": added_case, "fitted_fixed_accessories": fitted_case,
        "reduction_lower_bound_deg": reduction,
        "reduction_exceeds_tolerance": reduction is not None
        and radians(reduction) * radius > LENGTH_TOL_MM
        and fitted_case.get("post_contact_interference_observed", False),
    }


def _perimeter_cases(contact_points, z):
    if not contact_points:
        raise ValueError(f"No native bearing patches at Z{z:g}")
    left = min(contact_points, key=lambda point: point.x)
    right = max(contact_points, key=lambda point: point.x)
    front = min(contact_points, key=lambda point: point.y)
    rear = max(contact_points, key=lambda point: point.y)
    return {
        "left_edge": (1, -1, left, right),
        "right_edge": (1, 1, right, left),
        "front_edge": (0, 1, front, rear),
        "rear_edge": (0, -1, rear, front),
    }


def inspect_rotations(rack, base, shapes):
    """Report measured fixed-accessory angular travel and pending coupled motion."""
    frames = {name: base[name] for name in FRAMES}
    rail_reports = {}
    for rail_name, serial in (("RailFront", "F"), ("RailRear", "R")):
        rail = base[rail_name]
        locks = {name: shapes[name] for name in ("RailLock" + serial + "L", "RailLock" + serial + "R")}
        contacts = []
        end_contacts = {}
        for frame, side in zip(frames.values(), ("L", "R")):
            end = _bearing(frame, rail, rack.bottom)
            contacts.extend(end)
            end_contacts[side] = {"area_mm2": sum(face.Area for face in end),
                                  "vertices_mm": [_xyz(point) for point in _points(end)]}
        pivots = _perimeter_cases(_points(contacts), rack.bottom)
        rail_reports[rail_name] = {
            "end_seats": end_contacts,
            "rotations": {name: _comparison({rail_name: rail}, frames, locks, *case, rack.drop + 0.5)
                          for name, case in pivots.items()},
        }

    upper = {f"Upper{name}": _translated(shape, App.Vector(0, 0, rack.pitch))
             for name, shape in base.items()}
    clips = {name: shape for name, shape in shapes.items() if name.startswith("StackClip")}
    shoulders = [patch for name, shape in frames.items()
                 for patch in _bearing(shape, upper[f"Upper{name}"], rack.pitch)]
    pivots = _perimeter_cases(_points(shoulders), rack.pitch)
    stack = {name: _comparison(upper, base, clips, *case, rack.key_z + LENGTH_TOL_MM)
             for name, case in pivots.items()}
    return {
        "passed": False,
        "sweep_volume_tolerance_mm3": SWEEP_VOLUME_TOL_MM3,
        "rail_rocking": rail_reports,
        "stack_lift": {"rotations": stack, "shoulder_areas_mm2": [face.Area for face in shoulders],
                       "shoulder_vertices_mm": [_xyz(point) for point in _points(shoulders)]},
        "unresolved": [
            "Angles bound rigid motion with accessories fixed at the nominal installed pose. "
            "Coupled accessory movement and corner-specific diagonal lift still require bounds.",
            "A stop without positive post-contact interference remains unresolved.",
        ],
    }
