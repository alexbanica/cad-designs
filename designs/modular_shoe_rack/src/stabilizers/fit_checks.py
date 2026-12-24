"""Measure rigid translation and mating contacts against the native rack."""

import FreeCAD as App
import Part

from stabilizers.reference import rack_document

LENGTH_TOL_MM = 0.01
INTERFERENCE_MM3 = 0.001
KERNEL_TOL_MM = 1e-7
SWEEP_VOLUME_TOL_MM3 = 1e-9
AXES = ("X", "Y", "Z")
FRAMES = ("FrameLeft", "FrameRight")
RAILS = ("RailFront", "RailRear")


def _vector(axis, distance):
    values = [0.0, 0.0, 0.0]
    values[axis] = distance
    return App.Vector(*values)


def _translated(shape, offset):
    result = shape.copy()
    result.translate(offset)
    return result


def _bounds(shape):
    box = shape.BoundBox
    return tuple((getattr(box, axis + "Min"), getattr(box, axis + "Max")) for axis in AXES)


def _overlap(first, second):
    return all(min(high, other_high) - max(low, other_low) > KERNEL_TOL_MM
               for (low, high), (other_low, other_high) in zip(first, second))


def _intersection(moving, fixed):
    if not _overlap(_bounds(moving), _bounds(fixed)):
        return 0.0
    return moving.common(fixed).Volume


def _swept_face(face, bounds, axis, sign, distance, obstacles):
    """Intersect the exact translation prism of a planar boundary face."""
    low, high = bounds[axis]
    end = distance * sign
    envelope = list(bounds)
    envelope[axis] = (low + min(0.0, end), high + max(0.0, end))
    possible = [(name, shape) for name, shape, box in obstacles if _overlap(envelope, box)]
    if not possible:
        return
    prism = face.extrude(_vector(axis, end))
    if not prism.isValid() or not prism.Solids:
        raise ValueError("Invalid native translation prism")
    for name, shape in possible:
        patch = prism.common(shape)
        if patch.Volume > SWEEP_VOLUME_TOL_MM3:
            yield name, patch


def _travel(movers, obstacles, axis, sign, limit):
    """Find first contact over an entire straight path of planar native solids.

    Moving boundary prisms cover the newly occupied volume. A normal face
    gives first travel directly from the intersection's near plane. For an
    oblique face, bisect the nested prisms to bound first interference.
    """
    obstacles = [(name, shape, _bounds(shape)) for name, shape in obstacles.items()]
    hits = []
    initial = []
    vector = _vector(axis, sign)
    for moving_name, moving in movers.items():
        for fixed_name, fixed, _ in obstacles:
            volume = _intersection(moving, fixed)
            if volume > INTERFERENCE_MM3:
                initial.append([moving_name, fixed_name, volume])
        for face in moving.Faces:
            if abs(face.normalAt(0, 0).dot(vector)) <= KERNEL_TOL_MM:
                continue
            bounds = _bounds(face)
            for fixed_name, patch in _swept_face(face, bounds, axis, sign, limit, obstacles):
                if bounds[axis][1] - bounds[axis][0] <= KERNEL_TOL_MM:
                    index = int(sign < 0)
                    location = _bounds(patch)[axis][index]
                    lower = upper = max(0.0, sign * (location - bounds[axis][index]))
                else:
                    other = [entry for entry in obstacles if entry[0] == fixed_name]
                    lower, upper = 0.0, limit
                    while upper - lower > LENGTH_TOL_MM / 4:
                        middle = (lower + upper) / 2
                        if next(_swept_face(face, bounds, axis, sign, middle, other), None):
                            upper = middle
                        else:
                            lower = middle
                hits.append((lower, upper, moving_name, fixed_name, face))

    evidence = {"axis": AXES[axis], "direction": sign, "swept_limit_mm": limit,
                "initial_interference_mm3": initial, "contact": None}
    if not hits:
        evidence["clear_through_limit"] = not initial
        return evidence

    lower = min(hit[0] for hit in hits)
    _, upper, moving_name, fixed_name, face = min(hits, key=lambda hit: hit[1])
    fixed = next(shape for name, shape, _ in obstacles if name == fixed_name)
    moving = movers[moving_name]
    before = max(0.0, lower - LENGTH_TOL_MM)
    after = upper + LENGTH_TOL_MM
    stop_face = _translated(face, vector * upper)
    separation, nearest, _ = stop_face.distToShape(fixed)
    contact_patch = stop_face.common(fixed)
    evidence["contact"] = {
        "travel_interval_mm": [lower, upper],
        "moving": moving_name,
        "fixed": fixed_name,
        "distance_at_upper_bound_mm": separation,
        "face_overlap_at_upper_bound_mm2": 0.0 if contact_patch.isNull() else contact_patch.Area,
        "witness_pair_mm": [[point.x, point.y, point.z] for point in nearest[0]]
        if nearest else [],
        "before_interference_mm3": _intersection(_translated(moving, vector * before), fixed),
        "after_interference_mm3": _intersection(_translated(moving, vector * after), fixed),
    }
    return evidence


def _axis_reports(movers, bare, additions, axes, limit):
    records = {}
    for axis, sign in axes:
        name = AXES[axis] + ("+" if sign > 0 else "-")
        bare_case = _travel(movers, bare, axis, sign, limit)
        fitted_case = _travel(movers, bare | additions, axis, sign, limit)
        fitted_upper = _upper_travel(fitted_case)
        bare_lower = None
        if bare_case["contact"] and not bare_case["initial_interference_mm3"]:
            bare_lower = bare_case["contact"]["travel_interval_mm"][0]
        elif bare_case.get("clear_through_limit"):
            bare_lower = limit
        reduction = bare_lower - fitted_upper if None not in (bare_lower, fitted_upper) else None
        records[name] = {"bare": bare_case, "fitted_fixed_accessories": fitted_case,
                         "reduction_lower_bound_mm": reduction,
                         "reduction_exceeds_tolerance": reduction is not None
                         and reduction > LENGTH_TOL_MM}
    return records


def _upper_travel(record):
    contact = record["contact"]
    if contact is not None and not record["initial_interference_mm3"]:
        return contact["travel_interval_mm"][1]
    return None


def _rail_checks(rack, base, shapes):
    launch = rack.entry - rack.bottom
    frames = {name: base[name] for name in FRAMES}
    rails = {name: base[name] for name in RAILS}
    axes = [(axis, sign) for axis in range(3) for sign in (-1, 1)]
    reports = {}
    for frame_index, (frame_name, frame) in enumerate(frames.items()):
        outward = -1 if frame_index == 0 else 1
        for rail_index, (rail_name, rail) in enumerate(rails.items()):
            corner = ("F" if rail_index == 0 else "R") + ("L" if frame_index == 0 else "R")
            lock_name = "RailLock" + corner
            lock = {lock_name: shapes[lock_name]}
            bare = {frame_name: frame}
            mover = {rail_name: rail}
            axes_report = _axis_reports(mover, bare, lock, axes, rack.drop + 1)
            retention = _travel(lock, bare, 0, outward, rack.side + 2)
            stop_registration = _travel(lock, bare, 2, 1, rack.drop + 1)
            lift = _upper_travel(axes_report["Z+"]["fitted_fixed_accessories"])
            lock_lift = _upper_travel(stop_registration)
            reports[corner] = {
                "translations": axes_report,
                "straight_outward_lock_withdrawal": retention,
                "lock_upward_play": stop_registration,
                "lift_upper_bound_for_aligned_translation_mm": (
                    lift + lock_lift if lift is not None and lock_lift is not None else None
                ),
                "installation_note": "Straight outward native-solid sweep tests the relaxed catch.",
            }

    raised = {name: _translated(shape, App.Vector(0, 0, launch)) for name, shape in rails.items()}
    release = {
        "lift_without_locks": _travel(rails, frames, 2, 1, launch),
        "frames_outward_at_entry_height": {
            name: _travel({name: shape}, raised, 0, sign, rack.side + rack.play)
            for sign, (name, shape) in zip((-1, 1), frames.items())
        },
    }
    return {"ends": reports, "release": release}


def _brace_checks(base, shape):
    brace = {"RearStabilizer": shape}
    frames = {name: base[name] for name in FRAMES}
    rails = {name: base[name] for name in RAILS}
    return {
        "frame_translation_probes": {
            name: _axis_reports({name: frame}, rails, brace, [(0, -1), (0, 1)], 2.0)
            for name, frame in frames.items()
        },
        "straight_rearward_brace_withdrawal": _travel(brace, frames, 1, 1, 12.0),
    }


def _stack_checks(rack, base, shapes):
    lower = {name: base[name] for name in FRAMES}
    upper = {f"Upper{name}": _translated(shape, App.Vector(0, 0, rack.pitch))
             for name, shape in lower.items()}
    clips = {name: shape for name, shape in shapes.items() if name.startswith("StackClip")}
    axes = [(0, -1), (0, 1), (1, -1), (1, 1), (2, 1)]
    return {
        "seated_upper_frame_translations": _axis_reports(
            upper, lower, clips, axes, rack.key_z + LENGTH_TOL_MM
        ),
        "clip_outward_withdrawal": {
            name: _travel({name: clip}, lower | upper, 0, -1 if name.endswith("L") else 1, 12)
            for name, clip in clips.items()
        },
    }


def _panel_lift(rack, panel, obstacles):
    """Enclose all deck and rib placements during vertical removal."""
    bounds = panel.BoundBox
    surroundings = [shape.BoundBox.ZMax for shape in obstacles.values()]
    lift = max(surroundings) - bounds.ZMin + LENGTH_TOL_MM
    rib_crop = Part.makeBox(bounds.XLength, bounds.YLength, rack.rail_top - bounds.ZMin,
                            App.Vector(bounds.XMin, bounds.YMin, bounds.ZMin))
    ribs = panel.common(rib_crop).Solids
    if len(ribs) != len(rack.rib_centers):
        raise ValueError(f"Expected {len(rack.rib_centers)} separate panel ribs")
    deck_bounds = [(bounds.XMin, bounds.XMax), (bounds.YMin, bounds.YMax),
                   (rack.rail_top, bounds.ZMax)]
    regions = [("deck", deck_bounds)]
    regions.extend((f"rib {index}", _bounds(rib)) for index, rib in enumerate(ribs, 1))
    collisions = []
    for region, ((x_min, x_max), (y_min, y_max), (z_min, z_max)) in regions:
        x_play, y_play = rack.grid_clearance, rack.rib_end_clearance
        envelope = Part.makeBox(
            x_max - x_min + 2 * x_play, y_max - y_min + 2 * y_play, z_max - z_min + lift,
            App.Vector(x_min - x_play, y_min - y_play, z_min),
        )
        for name, obstacle in obstacles.items():
            volume = _intersection(envelope, obstacle)
            if volume > INTERFERENCE_MM3:
                collisions.append([region, name, volume])
    return {"lift_mm": lift, "regions": len(regions), "clear": not collisions,
            "conservative_overlap_mm3": collisions}


def inspect_fit(kit_width, shapes):
    """Report separate contact, coupled-motion and release evidence."""
    from stabilizers.brace_checks import inspect_brace_rotations
    from stabilizers.flex_checks import check_brace_flex, check_clip_flex, check_rail_flex
    from stabilizers.parameters import KitDimensions
    from stabilizers.rail_coupling import inspect_rail_coupling
    from stabilizers.rotation_checks import inspect_rotations
    from stabilizers.stack_coupling import inspect_stack_coupling

    kit = KitDimensions(width=kit_width)
    with rack_document(kit_width) as (rack, document):
        base = {name: document.getObject(name).Shape for name in (*FRAMES, *RAILS)}
        from validate import joints

        rack_joints = joints(rack, [base[name] for name in FRAMES], [base[name] for name in RAILS])
        base["GridFloor"] = document.getObject("GridFloor").Shape
        locks = {name: shape for name, shape in shapes.items() if name.startswith("RailLock")}
        panel = _panel_lift(rack, base["GridFloor"],
                            {name: base[name] for name in (*FRAMES, *RAILS)} | locks)
        rail = _rail_checks(rack, base, shapes)
        stack = _stack_checks(rack, base, shapes)
        brace = inspect_brace_rotations(rack, base, shapes["RearStabilizer"], kit)
        rotations = inspect_rotations(rack, base, shapes)
        rail_coupling = inspect_rail_coupling(rack, base, shapes, rotations)
        stack_coupling = inspect_stack_coupling(rack, kit, base, shapes)
        release = {
            "rail_locks": check_rail_flex(rack, kit, base, shapes),
            "rear_brace": check_brace_flex(rack, kit, base, shapes),
            "stack_clips": check_clip_flex(rack, kit, base, shapes),
        }
        unresolved = [
            issue
            for report in (rail_coupling, stack_coupling) if not report["passed"]
            for issue in report["unresolved"]
        ]
        if not panel["clear"]:
            unresolved.append("The vertical panel path after brace removal intersects native geometry.")
        if not brace["principal_roll_bounds"]["passed"]:
            unresolved.append("The opposed and same-direction fitted roll bounds are unresolved.")
        if not (release["rear_brace"]["passed"] and all(
            item["passed"] for family in ("rail_locks", "stack_clips")
            for item in release[family].values()
        )):
            unresolved.append("At least one flex, withdrawal, bearing-root or finger corridor check failed.")
        measured_rotations = [
            result["fitted_fixed_accessories"]
            for group in rotations["rail_rocking"].values()
            for result in group["rotations"].values()
        ] + [case["fitted_fixed_accessories"]
             for case in rotations["stack_lift"]["rotations"].values()]
        if any("unresolved" in item for item in measured_rotations):
            unresolved.append("The kernel did not resolve at least one nominal angular sweep.")
        return {"passed": not unresolved, "width_mm": kit_width,
                "sweep_volume_tolerance_mm3": SWEEP_VOLUME_TOL_MM3,
                "rack_seating_capture_and_assembly": rack_joints,
                "panel_lift_after_unstacking_and_brace_removal": panel,
                "rail_locks": rail, "rear_brace": brace, "stack_clips": stack,
                "angular_motion": rotations, "geometric_release": release,
                "coupled_rail_motion": rail_coupling, "coupled_stack_motion": stack_coupling,
                "unresolved": unresolved}
