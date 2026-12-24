"""Probe rear-brace rigid travel against native seated rail and frame solids."""

from math import atan, cos, degrees, radians, sin

from math import cos, radians, sin

import FreeCAD as App

from stabilizers.parameters import BRACE_GRIP_HEIGHT, BRACE_TIE_GRIP_LIP
import Part


FRAMES = ("FrameLeft", "FrameRight")
RAILS = ("RailFront", "RailRear")
Y_AXIS = App.Vector(0, 1, 0)
FACE_TOL = 1e-6
VOLUME_TOL = 1e-6
CONTACT_PROBE_STEP_DEG = 0.125
CONTACT_BRACKET_DEG = 0.001
MAX_ROLL_DEG = 3.5


def _shifted(shape, x, z=0):
    result = shape.copy()
    result.translate(App.Vector(x, 0, z))
    return result


def _rolled(shape, pivot, angle):
    result = shape.copy()
    result.rotate(pivot, Y_AXIS, angle)
    return result


def _interference(a, b):
    first, second = a.BoundBox, b.BoundBox
    if any(min(getattr(first, axis + "Max"), getattr(second, axis + "Max"))
           - max(getattr(first, axis + "Min"), getattr(second, axis + "Min")) <= FACE_TOL
           for axis in "XYZ"):
        return 0.0
    return a.common(b).Volume


def _faces_on_plane(shape, axis, coordinate):
    for face in shape.Faces:
        bounds = face.BoundBox
        if all(abs(getattr(bounds, axis + end) - coordinate) <= FACE_TOL
               for end in ("Min", "Max")):
            yield face


def _seat_edges(frame, rails, rack):
    """Use common native seat patches to choose a non-penetrating roll edge."""
    rails_at_seat = [face for rail in rails for face in _faces_on_plane(rail, "Z", rack.bottom)]
    patches = [patch for face in _faces_on_plane(frame, "Z", rack.bottom)
               for other in rails_at_seat for patch in face.common(other).Faces
               if patch.Area > FACE_TOL]
    if not patches:
        raise ValueError("Rear brace probe could not locate the native rail seat")
    return {-1: max(patch.BoundBox.XMax for patch in patches),
            1: min(patch.BoundBox.XMin for patch in patches)}


def _contact_probe(frame, obstacles, pivot, sign):
    """Sample native intersections, then refine the first observed crossing."""
    def overlaps(angle):
        moved = _rolled(frame, pivot, sign * angle)
        return {name: _interference(moved, fixed) for name, fixed in obstacles.items()}

    lower = 0.0
    nominal = overlaps(lower)
    if max(nominal.values()) > VOLUME_TOL:
        raise ValueError(f"Initial roll probe overlaps fixed geometry: {nominal}")
    for index in range(1, round(MAX_ROLL_DEG / CONTACT_PROBE_STEP_DEG) + 1):
        upper = index * CONTACT_PROBE_STEP_DEG
        upper_hits = overlaps(upper)
        if max(upper_hits.values()) > VOLUME_TOL:
            while upper - lower > CONTACT_BRACKET_DEG:
                middle = (upper + lower) / 2
                middle_hits = overlaps(middle)
                if max(middle_hits.values()) > VOLUME_TOL:
                    upper, upper_hits = middle, middle_hits
                else:
                    lower = middle
            return {"last_clear_deg": lower, "first_interference_deg": upper,
                    "overlap_above_mm3": upper_hits}
        lower = upper
    return {"last_clear_deg": lower, "first_interference_deg": None,
            "overlap_above_mm3": None}


def _bearing_bands(frame, brace, x, direction, centers, height):
    """Project actual opposing brace faces onto native post faces to measure bearing area."""
    post_faces = list(_faces_on_plane(frame, "X", x))
    bands = []
    for center in centers:
        candidates = []
        for face in brace.Faces:
            bounds = face.BoundBox
            gap = direction * (bounds.XMin - x)
            if (bounds.XLength > FACE_TOL or gap <= FACE_TOL or gap > 2.0
                    or bounds.ZMax > center + height / 2 + FACE_TOL
                    or bounds.ZMin < center - height / 2 - FACE_TOL):
                continue
            projected = _shifted(face, x - bounds.XMin)
            patches = [patch for post_face in post_faces
                       for patch in projected.common(post_face).Faces if patch.Area > FACE_TOL]
            if patches:
                area = sum(patch.Area for patch in patches)
                z = sum(patch.Area * patch.CenterOfMass.z for patch in patches) / area
                candidates.append((gap, area, z))
        if not candidates:
            raise ValueError(f"Missing rear-brace bearing at X{x:g}, Z{center:g}")
        gap, area, z = min(candidates)
        bands.append({"gap_mm": gap, "projected_area_mm2": area, "center_z_mm": z})
    return bands


def _moment_bearings(rack, base, brace, kit):

    result = {}
    for index, name in enumerate(FRAMES):
        outside = rack.width if index else 0.0
        outward = 1 if index else -1
        inside = outside - outward * rack.side
        outer = _bearing_bands(base[name], brace, outside, outward,
                               kit.brace_grip_heights, BRACE_GRIP_HEIGHT)
        inner = _bearing_bands(base[name], brace, inside, -outward,
                               kit.brace_grip_heights, BRACE_GRIP_HEIGHT)
        couples = []
        for lower, upper in ((outer[0], inner[1]), (inner[0], outer[1])):
            arm = upper["center_z_mm"] - lower["center_z_mm"]
            if arm <= FACE_TOL:
                raise ValueError(f"No vertically separated opposing bearing at {name}")
            clearance = lower["gap_mm"] + upper["gap_mm"]
            couples.append({"lever_arm_mm": arm, "opposed_gap_sum_mm": clearance,
                            "relative_roll_small_angle_estimate_deg": degrees(atan(clearance / arm))})
        result[name] = {"outer": outer, "inner": inner, "opposing_couples": couples}
    return result


def _co_roll_witness(rack, base, brace, kit, pivots, angle):
    """Conservatively enclose the rear posts along a continuously co-rolling path."""

    # In brace coordinates each identically rolled frame translates by
    # (R^-1 - I)(frame pivot - brace pivot). No Y geometry moves.
    radians_angle = radians(angle)
    bounds = brace.BoundBox
    front_depth = rack.depth - bounds.YMin
    front_volume = brace.common(Part.makeBox(
        bounds.XLength, front_depth, bounds.ZLength,
        App.Vector(bounds.XMin, bounds.YMin, bounds.ZMin),
    )).Volume
    grip_sections = [brace.common(Part.makeBox(
        bounds.XLength, front_depth, BRACE_GRIP_HEIGHT,
        App.Vector(bounds.XMin, bounds.YMin, center - BRACE_GRIP_HEIGHT / 2),
    )) for center in kit.brace_grip_heights]
    grip_volume = sum(section.Volume for section in grip_sections)
    coverage = abs(front_volume - grip_volume) <= VOLUME_TOL
    clear_of_rails = all(base[name].BoundBox.YMax < bounds.YMin for name in RAILS)
    samples = {}
    for index, name in enumerate(FRAMES):
        x = rack.width - rack.side if index else 0.0
        arm = pivots[name].x - rack.width / 2
        dx = (cos(radians_angle) - 1) * arm
        dz = sin(radians_angle) * arm
        frame = base[name]
        windows = []
        for center, section in zip(kit.brace_grip_heights, grip_sections):
            lower = center - BRACE_GRIP_HEIGHT / 2
            upper = center + BRACE_GRIP_HEIGHT / 2
            low, high = lower - max(0, dz), upper - min(0, dz)
            front = section.BoundBox.YMin
            post_front = rack.depth - rack.post
            window = Part.makeBox(rack.side, rack.depth - front, high - low,
                                  App.Vector(x, front, low))
            post = Part.makeBox(rack.side, rack.post, high - low,
                                App.Vector(x, post_front, low))
            native_post = frame.common(window)
            post_in_window = (abs(native_post.Volume - post.Volume) <= VOLUME_TOL
                              and abs(native_post.common(post).Volume - post.Volume) <= VOLUME_TOL)
            sweep = Part.makeBox(rack.side + abs(dx), rack.post, BRACE_GRIP_HEIGHT,
                                 App.Vector(x + min(0, dx), post_front, lower))
            windows.append({"nominal_post_is_prismatic": post_in_window,
                            "interference_bound_mm3": _interference(sweep, brace)})
        terminal = _shifted(frame, dx, dz).common(brace)
        intersections = []
        for solid in terminal.Solids:
            if solid.Volume <= VOLUME_TOL:
                continue
            box = solid.BoundBox
            intersections.append({"volume_mm3": solid.Volume,
                                  "yz_bounds_mm": [box.YMin, box.YMax, box.ZMin, box.ZMax]})
        samples[name] = {"relative_x_at_end_mm": dx, "relative_z_at_end_mm": dz,
                         "bearing_height_windows": windows,
                         "terminal_intersections": intersections}
    post_clear = all(window["nominal_post_is_prismatic"]
                     and window["interference_bound_mm3"] <= VOLUME_TOL
                     for sample in samples.values() for window in sample["bearing_height_windows"])
    terminal_collision = any(sample["terminal_intersections"] for sample in samples.values())
    shifted_frames = {name: _shifted(base[name], sample["relative_x_at_end_mm"])
                      for name, sample in samples.items()}
    tie_contacts = _top_tie_stops(rack, shifted_frames, brace)
    vertical_lower = [samples[name]["relative_z_at_end_mm"] - stops["above_tie"]["gap_mm"]
                      for name, stops in tie_contacts.items() if stops["above_tie"]]
    vertical_upper = [samples[name]["relative_z_at_end_mm"] + stops["under_tie"]["gap_mm"]
                      for name, stops in tie_contacts.items() if stops["under_tie"]]
    adjustment_min = max(vertical_lower) if vertical_lower else None
    adjustment_max = min(vertical_upper) if vertical_upper else None
    return {"angle_deg": angle, "posts": samples, "grip_only_contact_coverage": coverage,
            "clear_of_fixed_rails": clear_of_rails, "terminal_collision": terminal_collision,
            "terminal_axial_stops": tie_contacts,
            "terminal_common_z_adjustment_bounds_mm": [adjustment_min, adjustment_max],
            "common_z_adjustment_excluded": adjustment_min is not None
            and adjustment_max is not None and adjustment_min > adjustment_max + FACE_TOL,
            "clear_brace_throughout": (coverage and post_clear and clear_of_rails
                                       and not terminal_collision)}


def _top_tie_stops(rack, base, brace):
    """Measure projected horizontal jaw contacts if present in the native design."""
    result = {}
    for name in FRAMES:
        stops = {}
        for label, z, direction in (("under_tie", rack.pitch - rack.post, -1),
                                    ("above_tie", rack.pitch, 1)):
            tie_faces = list(_faces_on_plane(base[name], "Z", z))
            contacts = []
            for face in brace.Faces:
                box = face.BoundBox
                gap = direction * (box.ZMin - z)
                if box.ZLength > FACE_TOL or gap < -FACE_TOL or gap > 3.0:
                    continue
                projected = _shifted(face, 0, z - box.ZMin)
                patches = [patch for tie in tie_faces for patch in projected.common(tie).Faces
                           if patch.Area > FACE_TOL]
                if patches:
                    contacts.append({"gap_mm": max(0.0, gap),
                                     "projected_area_mm2": sum(patch.Area for patch in patches),
                                     "y_bounds_mm": [min(patch.BoundBox.YMin for patch in patches),
                                                     max(patch.BoundBox.YMax for patch in patches)]})
            stops[label] = min(contacts, key=lambda contact: contact["gap_mm"]) if contacts else None
        result[name] = stops
    return result


def _witness_displacements(rack, pivots, signs, angle):
    result = {}
    for name in FRAMES:
        pivot = pivots[name]
        rotation = App.Rotation(Y_AXIS, signs[name] * angle)
        x = rack.side / 2 if name == "FrameLeft" else rack.width - rack.side / 2
        for station, y in (("front", rack.post / 2), ("rear", rack.depth - rack.post / 2)):
            point = App.Vector(x, y, rack.pitch - rack.post / 2)
            result[f"{name}_{station}"] = (rotation.multVec(point - pivot) + pivot - point).x
    return result


def _first_limit(per_frame):
    hits = [record["first_interference_deg"] for record in per_frame.values()
            if record["first_interference_deg"] is not None]
    return min(hits) if hits else None


def _principal_roll_bounds(rack, kit, bearings, jaws, cases, bare_sweeps):
    """Bound the principal sway and spread modes with a free rigid brace."""
    maximum_relative_deg = 0.7
    maximum_brace_deg = 0.5
    relative = radians(maximum_relative_deg)
    brace_angle = radians(maximum_brace_deg)
    bare_domain = radians(MAX_ROLL_DEG)
    gap = max(couple["opposed_gap_sum_mm"] for side in bearings.values()
              for couple in side["opposing_couples"])
    lever = min(couple["lever_arm_mm"] for side in bearings.values()
                for couple in side["opposing_couples"])
    width_loss = rack.side * (1 - cos(relative))
    overlap = BRACE_TIE_GRIP_LIP - (
        gap / 2 + (rack.pitch - max(kit.brace_grip_heights)) * sin(relative) + width_loss
    )
    complete_jaws = all(all(stops.values()) for stops in jaws.values())
    if not complete_jaws:
        return {"passed": False, "reason": "An opposed axial jaw is missing"}
    jaw_gap = max(sum(stop["gap_mm"] for stop in stops.values()) for stops in jaws.values())
    # During roll each tie stays near its original height because the frame
    # rolls about a lower seat edge located within the thickness of the frame.
    tie_shift = rack.side * sin(bare_domain) + (rack.pitch - rack.bottom) * (1 - cos(bare_domain))
    jaw_span = rack.width - 2 * BRACE_TIE_GRIP_LIP
    required_axial_span = jaw_gap + 2 * tie_shift + 6 * (1 - cos(brace_angle))
    roll_barriers = (lever * sin(relative) > gap + width_loss
                     and overlap > FACE_TOL
                     and jaw_span * sin(brace_angle) > required_axial_span + FACE_TOL)
    case_limits = {}
    for name, case in cases.items():
        senses = {"sway_left": (-1, -1), "sway_right": (1, 1),
                  "spread_out": (-1, 1), "spread_in": (1, -1)}[name]
        bare_clear = min(bare_sweeps[frame, sign].get("clear_through_deg", 0.0)
                         for frame, sign in zip(FRAMES, senses))
        fitted = (maximum_relative_deg + maximum_brace_deg
                  if name.startswith("sway") else maximum_relative_deg)
        case_limits[name] = {"bare_continuously_clear_through_deg": bare_clear,
                             "bare_last_clear_probe_deg": min(
                                 entry["last_clear_deg"] for entry in case["bare"].values()
                             ),
                             "fitted_upper_bound_deg": fitted,
                             "reduction_lower_bound_deg": bare_clear - fitted}
    return {"passed": roll_barriers and all(case["reduction_lower_bound_deg"] > CONTACT_PROBE_STEP_DEG
                                            for case in case_limits.values()),
            "cases": case_limits, "remaining_tie_overlap_mm": overlap,
            "measured_grip_lever_mm": lever, "relative_roll_bound_deg": maximum_relative_deg,
            "brace_roll_bound_deg": maximum_brace_deg, "axial_separation_mm": jaw_span,
            "scope": "Matched principal rolls about the seated rail axes with a free rigid brace."}


def inspect_brace_rotations(rack, base, brace, kit):
    """Return matched roll probes and distinguish fixed from free brace travel."""
    from stabilizers.rotation_checks import _first_contact

    rails = {name: base[name] for name in RAILS}
    pivots = {}
    bare, fixed, bare_sweeps = {}, {}, {}
    threshold_deg = 1.45
    for name in FRAMES:
        edges = _seat_edges(base[name], tuple(rails.values()), rack)
        for sign in (-1, 1):
            pivot = App.Vector(edges[sign], rack.seats[-1], rack.bottom)
            pivots[name, sign] = pivot
            bare[name, sign] = _contact_probe(base[name], rails, pivot, sign)
            witness = App.Vector(pivot.x, pivot.y, rack.pitch)
            bare_sweeps[name, sign] = _first_contact(
                {name: base[name]}, rails, pivot, Y_AXIS * sign, 1, threshold_deg,
                CONTACT_BRACKET_DEG, witness,
            )
            fixed[name, sign] = _contact_probe(base[name], rails | {"RearStabilizer": brace}, pivot, sign)

    cases = {}
    for label, senses in (("sway_left", (-1, -1)), ("sway_right", (1, 1)),
                          ("spread_out", (-1, 1)), ("spread_in", (1, -1))):
        signs = dict(zip(FRAMES, senses))
        axes = {name: pivots[name, sign] for name, sign in signs.items()}
        bare_case = {name: bare[name, sign] for name, sign in signs.items()}
        fixed_case = {name: fixed[name, sign] for name, sign in signs.items()}
        clear = min(record["last_clear_deg"] for record in bare_case.values())
        fixed_clear = min(record["last_clear_deg"] for record in fixed_case.values())
        cases[label] = {"bare": bare_case, "fixed_brace_only": fixed_case,
                        "seat_pivot_x_mm": {name: axis.x for name, axis in axes.items()},
                        "bare_first_observed_interference_deg": _first_limit(bare_case),
                        "fixed_first_observed_interference_deg": _first_limit(fixed_case),
                        "bare_last_clear_witness_x_mm": _witness_displacements(rack, axes, signs, clear),
                        "fixed_last_clear_witness_x_mm": _witness_displacements(rack, axes, signs, fixed_clear)}
        if senses[0] == senses[1]:
            bare_upper = cases[label]["bare_first_observed_interference_deg"]
            angle = clear if bare_upper is None else bare_upper
            cases[label]["free_brace_co_roll"] = _co_roll_witness(rack, base, brace, kit, axes,
                                                                 angle * senses[0])
    bearings = _moment_bearings(rack, base, brace, kit)
    jaws = _top_tie_stops(rack, base, brace)
    return {"cases": cases, "moment_bearings": bearings, "top_tie_stops": jaws,
            "principal_roll_bounds": _principal_roll_bounds(
                rack, kit, bearings, jaws, cases, bare_sweeps
            ),
            "bare_continuous_sweeps": {f"{name}/{sign:+d}": evidence
                                      for (name, sign), evidence in bare_sweeps.items()},
            "probe_step_deg": CONTACT_PROBE_STEP_DEG, "refinement_deg": CONTACT_BRACKET_DEG,
            "positive_overlap_threshold_mm3": VOLUME_TOL,
            "scope": "Bare and fixed stops use sampled rail and brace interference. The free "
                     "brace witness allows axial sliding at both rear grips. Fixed-brace "
                     "limits alone establish neither sway nor spread improvement."}
