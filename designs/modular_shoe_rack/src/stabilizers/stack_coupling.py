"""Finite native contact witnesses for simultaneous clip and rack movement."""

from math import atan, degrees, dist, hypot

import FreeCAD as App
import Part

from stabilizers.parameters import (
    CLIP_GUIDE_GAP_MM,
    CLIP_GUIDE_HEIGHT_MM,
    CLIP_GUIDE_REACH_MM,
    CLIP_HOOK_GAP_MM,
    CLIP_HOOK_RETURN_MM,
    CLIP_INTERFACE_GUIDE_RISE_MM,
)


def _placement(rack, corner, point):
    x, y, z = point
    return (rack.width - x if corner[1] == "R" else x,
            rack.depth - y if corner[0] == "R" else y, z)


def _stock(rack, corner, shape, box, z_offset):
    world = [_placement(rack, corner, point) for point in zip(*box)]
    lo = [min(values) for values in zip(*world)]
    lo[2] -= z_offset
    span = [abs(high - low) for low, high in box]
    probe = Part.makeBox(*span, App.Vector(*lo))
    common = probe.common(shape)
    return (common.isValid() and abs(probe.Volume - common.Volume) <= 1e-7
            and probe.Volume > 1e-5)


def _contact(rack, corner, clip, frame, point, axis, plane, inward, region, z_offset):
    """Verify stock in a finite patch and clip material behind its witness."""
    tangents = tuple(index for index in range(3) if index != axis)
    clip_box = [(value - 0.02, value + 0.02) for value in point]
    clip_box[axis] = tuple(sorted((point[axis], point[axis] - inward * 0.05)))
    frame_box = list(clip_box)
    for tangent, span in zip(tangents, region):
        frame_box[tangent] = span
    frame_box[axis] = tuple(sorted((plane, plane + inward * 0.25)))
    backed = all(low < point[index] < high for index, (low, high) in zip(tangents, region))
    return {
        "point_local_mm": point,
        "normal_axis": "XYZ"[axis],
        "stock_plane_local_mm": plane,
        "stock_inward_sign": inward,
        "stock_box_local_mm": frame_box,
        "upper_frame": bool(z_offset),
        "verified": backed and _stock(rack, corner, clip, clip_box, 0)
        and _stock(rack, corner, frame, frame_box, z_offset),
    }


def _horizontal_bound(witnesses, axis):
    lower, upper, middle = (witness["point_local_mm"] for witness in witnesses)
    fraction = (middle[2] - lower[2]) / (upper[2] - lower[2])
    between = tuple(a + fraction * (b - a) for a, b in zip(lower, upper))
    separation = dist(between, middle)
    first, last, stop = (witness["stock_plane_local_mm"] for witness in witnesses)
    if not (0 < fraction < 1 and all(witness["verified"] for witness in witnesses)
            and all(abs(between[index] - middle[index]) <= 1e-9
                    for index in range(3) if index != axis)):
        return {"verified": False, "witnesses": witnesses}
    return {"verified": True, "witnesses": witnesses,
            "interpolation_fraction": fraction, "rigid_separation_mm": separation,
            "outward_translation_upper_bound_mm":
                (separation - ((1 - fraction) * first + fraction * last - stop))
                / (1 - fraction)}


def _corner(rack, kit, frame, clip, corner):
    pitch = rack.pitch
    low, high = kit.clip_lower_z, kit.clip_upper_z
    gap = CLIP_GUIDE_GAP_MM
    jaw = CLIP_HOOK_GAP_MM
    lip = CLIP_HOOK_RETURN_MM
    near_y = min(kit.clip_front_start, rack.post + gap)
    guide_z = pitch + CLIP_INTERFACE_GUIDE_RISE_MM + CLIP_GUIDE_HEIGHT_MM / 2
    mid_y = (near_y + kit.clip_front_end) / 2
    mid_x = CLIP_GUIDE_REACH_MM / 2

    def contact(point, axis, plane, inward, region, upper=False):
        return _contact(rack, corner, clip, frame, point, axis, plane, inward,
                        region, pitch if upper else 0)

    x = [
        contact((rack.side + gap, mid_y, low + lip / 2), 0, rack.side, -1,
                ((8, 17), (low, pitch - 0.1))),
        contact((rack.side + gap, mid_y, high - lip / 2), 0, rack.side, -1,
                ((8, 17), (high - 3, high)), True),
        contact((-gap, mid_y, guide_z), 0, 0, 1,
                ((8, 17), (pitch + 0.25, pitch + 5)), True),
    ]
    y = [
        contact((mid_x, near_y, low - jaw - 0.5), 1, rack.post, -1,
                ((0.4, 2), (low - 4, low))),
        contact((mid_x, near_y, high + jaw + 0.5), 1, rack.post, -1,
                ((0.4, 2), (high, high + 4)), True),
        contact((mid_x, -gap, guide_z), 1, 0, 1,
                ((0.4, 2), (pitch + 0.25, pitch + 5)), True),
    ]
    lift_x = rack.side - rack.key_x / 2
    lift_patch = ((2, 7), (8, 15))
    z = [contact((lift_x, rack.key_center, low - jaw), 2, low, 1, lift_patch),
         contact((lift_x, rack.key_center, high + jaw), 2, high, -1, lift_patch, True)]
    jaw_span = dist(*(item["point_local_mm"] for item in z))
    # Bound horizontal distance from the lower witness patch to each point
    # of the unchamfered key section, adding the full rigid clip witness span.
    key_x = (rack.side - rack.key_x, rack.side)
    key_y = (rack.key_center - rack.key_y / 2, rack.key_center + rack.key_y / 2)
    patch_dx = max(abs(a - b) for a in key_x for b in lift_patch[0])
    patch_dy = max(abs(a - b) for a in key_y for b in lift_patch[1])
    slope_arm = jaw_span + hypot(patch_dx, patch_dy)
    vertical_allowance = low + jaw_span - pitch - rack.seat_top
    retained = rack.key_z - rack.lead
    key_top = pitch + retained
    key_material = _stock(rack, corner, frame, (key_x, key_y, (key_top - 0.25, key_top)), 0)
    slope_limit = (retained - vertical_allowance) / slope_arm
    return {
        "X": _horizontal_bound(x, 0), "Y": _horizontal_bound(y, 1),
        "lift": {
            "verified": key_material and all(item["verified"] for item in z), "witnesses": z,
            "mouth_rise_intercept_mm": vertical_allowance,
            "mouth_rise_slope_multiplier_mm": slope_arm,
            "key_section_native_material_verified": key_material,
            "full_section_height_mm": retained,
            "slope_limit_for_positive_axial_overlap": slope_limit,
            "tilt_limit_deg_for_positive_axial_overlap": degrees(atan(slope_limit)),
        },
    }


def inspect_stack_coupling(rack, kit, base, shapes):
    """Report conditional bounds, including the domains that still need proof.

    A rigid map preserves the affine interpolation of the two lip witnesses.
    In the outward-moving frame coordinates, both lips must stay beyond their
    interior walls, and the middle guide must stay outside the upper member.
    Separation projected along the motion cannot exceed its Euclidean length.
    For lift, the separation projected vertically likewise cannot exceed the
    jaw span. The upper mouth and ledge are parallel. Their separation along
    vertical lines is at least the nominal ledge height above the mouth.
    """
    corners = {corner: _corner(rack, kit, base["FrameLeft" if corner.endswith("L") else "FrameRight"],
                               shapes["StackClip" + corner], corner)
               for corner in ("FL", "FR", "RL", "RR")}
    unresolved = [
        "The contact patches certify inequalities only while their witness points stay "
        "registered with the finite solid patches. The seated-connected set of clip poses "
        "has not been shown to remain in those domains.",
        "The horizontal bounds use untranslated orientation of the upper rack and one "
        "translation axis at a time. The lift bound allows diagonal tilt within its "
        "reported slope limit, with socket-to-key lateral registration still required.",
    ]
    if not all(report[mode]["verified"] for report in corners.values() for mode in ("X", "Y", "lift")):
        unresolved.append("At least one witness failed the native material containment check.")
    return {"passed": False, "conditional_contact_bounds": corners, "unresolved": unresolved}
