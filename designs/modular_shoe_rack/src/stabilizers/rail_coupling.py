"""Continuous witnesses for rigid rail and lock motion at seated joints."""

from math import degrees, radians

import FreeCAD as App

from stabilizers.fit_checks import (
    FRAMES,
    KERNEL_TOL_MM,
    LENGTH_TOL_MM,
    SWEEP_VOLUME_TOL_MM3,
    _translated,
    _travel,
    _vector,
)
from stabilizers.parameters import (
    LOCK_CATCH_AXIAL_CLEARANCE,
    LOCK_CATCH_HEIGHT,
    LOCK_CATCH_SIDE_CLEARANCE,
    LOCK_SPRING_BOTTOM,
)
from stabilizers.rotation_checks import _first_contact, _rotated


# Witness poses lie within the nominal catch and roof gaps. They are verified
# against native solids for the entire connecting path before use.
ROLL_LOCK_RISE_MM = 0.125
AXIAL_LOCK_RISE_MM = 0.1375
AXIAL_LOCK_OUTWARD_MM = 0.049
AXIAL_LOCK_TILT_RAD = 0.034
AXIAL_YAW_SIDE_SHIFT_MM = 0.14
AXIAL_YAW_OUTWARD_MM = 0.005
AXIAL_YAW_RAD = 0.035
MAX_RETAINED_OUTWARD_MM = 0.10


def _clear(event, limit, interval, clear, interference):
    if event.get("unresolved") or event.get(interference):
        return False
    if event.get(clear) is not None:
        return event[clear] >= limit - KERNEL_TOL_MM
    return event.get(interval, [0.0])[0] >= limit - KERNEL_TOL_MM


def _linear_clear(report, distance):
    if report.get("contact"):
        interval = report["contact"]["travel_interval_mm"]
        return not report["initial_interference_mm3"] and interval[0] >= distance - KERNEL_TOL_MM
    return report.get("clear_through_limit", False)


def _retention(name, lock, frame, outward):
    result = _travel({name: lock}, frame, 0, outward, MAX_RETAINED_OUTWARD_MM)
    contact = result.get("contact")
    result["positive_stop"] = bool(
        contact and not result["initial_interference_mm3"]
        and contact["travel_interval_mm"][1] <= MAX_RETAINED_OUTWARD_MM
        and contact["after_interference_mm3"] > SWEEP_VOLUME_TOL_MM3
    )
    return result


def _angular(mover, fixed, pivot, vector, angle, radius, witness):
    axis = max(range(3), key=lambda index: abs((vector.x, vector.y, vector.z)[index]))
    resolution = degrees(LENGTH_TOL_MM / (4 * radius))
    return _first_contact(mover, fixed, pivot, vector, axis, angle, resolution, witness)


def _angular_clear(result, angle):
    return _clear(result, angle, "contact_interval_deg", "clear_through_deg",
                  "initial_interference_mm3")


def _roll_witness(rail_name, rail, frames, locks, corner, bare):
    fixed = frames | {rail_name: rail}
    lifted = {}
    installation = {}
    for (name, lock), (frame_name, frame), outward in zip(locks.items(), frames.items(), (-1, 1)):
        lift = _travel({name: lock}, fixed, 2, 1, ROLL_LOCK_RISE_MM)
        pose = _translated(lock, _vector(2, ROLL_LOCK_RISE_MM))
        retained = _retention(name, pose, {frame_name: frame}, outward)
        lifted[name] = pose
        installation[name] = {"lift": lift, "retention": retained}
    setup_clear = all(_linear_clear(case["lift"], ROLL_LOCK_RISE_MM)
                      and case["retention"]["positive_stop"] for case in installation.values())
    result = {"lock_setup_clear_and_retained": setup_clear, "lock_setup": installation,
              "matched_bare_stop": bare["bare"], "counterexample": False}
    interval = bare["bare"].get("contact_interval_deg")
    if not setup_clear or not interval:
        return result

    angle, upper = interval
    radius = bare["witness_radius_mm"]
    report = _angular({rail_name: rail}, frames | lifted, App.Vector(*bare["pivot_mm"]),
                      App.Vector(*bare["axis"]), angle, radius,
                      App.Vector(*bare["witness_mm"]))
    unresolved_improvement = radians(upper - angle) * radius
    return result | {
        "seat_edge": corner,
        "fitted_path": report,
        "trial_angle_deg": angle,
        "maximum_resolvable_remaining_improvement_mm": unresolved_improvement,
        "counterexample": _angular_clear(report, angle) and unresolved_improvement <= LENGTH_TOL_MM,
    }


def _axial_witness(rack, rail_name, rail, frames, locks, side, yaw):
    outward = -1 if side == "L" else 1
    frame_name = FRAMES[int(side == "R")]
    lock_name = "RailLock" + rail_name[4] + side
    lock = locks[lock_name]
    other = {name: shape for name, shape in locks.items() if name != lock_name}
    fixed = frames | {rail_name: rail} | other
    mover = {rail_name: rail}
    bare = _travel(mover, frames, 0, outward, rack.drop + 1)
    result = {"matched_bare_stop": bare, "counterexample": False}
    if bare.get("initial_interference_mm3") or not bare["contact"]:
        return result
    distance, upper = bare["contact"]["travel_interval_mm"]
    if distance <= LENGTH_TOL_MM:
        return result

    centerward = -1 if rail_name == "RailRear" else 1
    registration_axis = 1 if yaw else 2
    registration_sign = -centerward if yaw else 1
    registration_distance = AXIAL_YAW_SIDE_SHIFT_MM if yaw else AXIAL_LOCK_RISE_MM
    outward_distance = AXIAL_YAW_OUTWARD_MM if yaw else AXIAL_LOCK_OUTWARD_MM
    registration = _travel({lock_name: lock}, fixed, registration_axis,
                           registration_sign, registration_distance)
    registered = _translated(lock, _vector(registration_axis,
                                           registration_sign * registration_distance))
    out = _travel({lock_name: registered}, fixed, 0, outward, outward_distance)
    prepared = _translated(registered, _vector(0, outward * outward_distance))
    shoulder_x = (rack.width if side == "R" else 0) - outward * (
        rack.side + LOCK_CATCH_AXIAL_CLEARANCE - outward_distance
    )
    shoulder_y = rack.seats[int(rail_name == "RailRear")]
    shoulder_z = LOCK_SPRING_BOTTOM + LOCK_CATCH_HEIGHT
    if yaw:
        shoulder_y += centerward * (
            rack.foot - rack.seats[0] + LOCK_CATCH_SIDE_CLEARANCE - registration_distance
        )
        axis = _vector(2, outward * centerward)
        angle = degrees(AXIAL_YAW_RAD)
    else:
        shoulder_z += registration_distance
        axis = _vector(1, outward)
        angle = degrees(AXIAL_LOCK_TILT_RAD)
    pivot = App.Vector(shoulder_x, shoulder_y, shoulder_z)
    witness = max((vertex.Point for vertex in prepared.Vertexes),
                  key=lambda point: axis.cross(point - pivot).Length)
    tilt = _angular({lock_name: prepared}, fixed, pivot, axis, angle,
                    axis.cross(witness - pivot).Length, witness)
    parked = _rotated(prepared, pivot, axis, angle)
    retention = _retention(lock_name, parked, {frame_name: frames[frame_name]}, outward)
    setup_clear = (_linear_clear(registration, registration_distance)
                   and _linear_clear(out, outward_distance)
                   and _angular_clear(tilt, angle) and retention["positive_stop"])
    result.update({
        "lock_registration": registration, "lock_outward": out, "lock_rotation": tilt,
        "lock_rotation_pivot_mm": [pivot.x, pivot.y, pivot.z],
        "lock_rotation_axis": [axis.x, axis.y, axis.z], "lock_rotation_angle_deg": angle,
        "lock_retention": retention, "lock_setup_clear_and_retained": setup_clear,
    })
    if not setup_clear:
        return result

    report = _travel(mover, frames | other | {lock_name: parked}, 0, outward, distance)
    return result | {
        "fitted_path": report, "trial_mm": distance,
        "maximum_resolvable_remaining_improvement_mm": upper - distance,
        "counterexample": _linear_clear(report, distance) and upper - distance <= LENGTH_TOL_MM,
    }


def inspect_rail_coupling(rack, base, shapes, rotation_report):
    """Check retained motions that can defeat the fixed-lock reductions."""
    frames = {name: base[name] for name in FRAMES}
    reports = {}
    for rail_name, row in rotation_report["rail_rocking"].items():
        rail = base[rail_name]
        serial = rail_name[4]
        locks = {name: shapes[name] for name in ("RailLock" + serial + "L", "RailLock" + serial + "R")}
        reports[rail_name] = {
            "rocking_about_transverse_width_axis": {
                edge: _roll_witness(rail_name, rail, frames, locks, edge, row["rotations"][edge])
                for edge in ("front_edge", "rear_edge")
            },
            "axial_translation": {
                side: {
                    "pitch": _axial_witness(rack, rail_name, rail, frames, locks, side, yaw=False),
                    "yaw": _axial_witness(rack, rail_name, rail, frames, locks, side, yaw=True),
                }
                for side in ("L", "R")
            },
        }
    return {
        "passed": False,
        "witness_inputs": {
            "rocking_lock_rise_mm": ROLL_LOCK_RISE_MM,
            "axial_pitch_lock_rise_mm": AXIAL_LOCK_RISE_MM,
            "axial_pitch_lock_outward_mm": AXIAL_LOCK_OUTWARD_MM,
            "axial_pitch_rad": AXIAL_LOCK_TILT_RAD,
            "axial_yaw_lock_side_shift_mm": AXIAL_YAW_SIDE_SHIFT_MM,
            "axial_yaw_lock_outward_mm": AXIAL_YAW_OUTWARD_MM,
            "axial_yaw_rad": AXIAL_YAW_RAD,
            "maximum_retained_outward_mm": MAX_RETAINED_OUTWARD_MM,
        },
        "witnesses": reports,
        "unresolved": [
            "Witness paths can disprove a modeled reduction but cannot bound all admissible poses.",
            "Coupled rocking about the left and right seat edges remains unbounded.",
        ],
    }
