"""Measure hub seating, dovetail retention and independent release on the assembled rack."""

import FreeCAD as App
import Part

from components import clips
from geometry import blocked, bounds, box, clear, drives, filled, move, near, require, sweep_clear
import parameters as p


def _compound(shapes):
    return Part.makeCompound(list(shapes))


def _rigid_release(clip, left, profile, obstacles, other):
    shift = profile["shift"]
    root_x = clips.SHOE_END + shift
    tooth_x = p.TOOTH_X + shift
    tooth = box(clips.clip_x(left, tooth_x, p.TOOTH_W), p.TOOTH_Y, clips.TOOTH_BOTTOM,
                p.TOOTH_W, p.TOOTH_D, p.ENGAGE)
    filled(clip, tooth, "Index tooth engagement")
    land_x = clips.clip_x(left, tooth_x-p.SLIDE, p.LAND_W)
    land = box(land_x, p.LAND_Y, clips.TOOTH_BOTTOM+p.LEAD_H,
               p.LAND_W, p.LAND_D, p.ENGAGE-p.LEAD_H)
    filled(clip, land, "Full locating land")
    clear(land, obstacles[0], "Locating land seated")
    for dx, dy in ((p.DIM, 0), (-p.DIM, 0), (0, p.DIM), (0, -p.DIM)):
        blocked(move(land, dx, dy), obstacles[0], "Locked tooth translation")
        blocked(move(land, dx, dy, 2*p.SLIDE), obstacles[0], "Locked at dovetail lift limit")
    outward = -1 if left else 1
    blocked(move(clip, dx=outward * (p.SLIDE + .1)), obstacles[0], "Locked shoe withdrawal")
    # The 1:2 dovetail slopes convert lateral clearance to twice that vertical play.
    blocked(move(clip, dz=2 * p.SLIDE + .1), obstacles[0], "Captured dovetail lift")

    # Move the moving spring envelope upward with the root fixed. Use the
    # tooth's minimum lifted Z for the conservative sliding envelope.
    reach = tooth_x + p.TOOTH_W + clips.PAD_LENGTH - root_x
    spring = box(clips.clip_x(left, root_x, reach), p.LAND_Y, clips.TOOTH_BOTTOM,
                 reach, p.LAND_D, bounds(clip)[5] - clips.TOOTH_BOTTOM)
    rigid = clip.cut(spring)
    lift = p.ENGAGE + p.SLIDE
    ratio = lift / (tooth_x - p.SLIDE - root_x)
    finger_lift = ratio * reach
    high_spring = box(clips.clip_x(left, root_x, reach), p.LAND_Y, clips.RAIL_TOP + p.SLIDE,
                      reach, p.LAND_D, clips.SHOE_TOP + clips.SPRING_T + clips.PAD_T
                      + finger_lift - clips.RAIL_TOP - p.SLIDE)
    require(clips.SHOE_TOP > clips.RAIL_TOP + p.SLIDE, "Spring root needs rail clearance")
    # The unlifted tooth rises monotonically through the open-top seat.
    approach = box(land_x, p.LAND_Y, clips.TOOTH_BOTTOM,
                   p.LAND_W, p.LAND_D, p.ENGAGE + finger_lift)
    for context in (*obstacles, other):
        clear(approach, context, "Index tooth lifting corridor")
    travel = (outward * (root_x + reach + p.SLIDE), 0, 0)
    for obstacle in (*obstacles, other):
        sweep_clear(rigid, travel, obstacle, "Released shoe travel")
        sweep_clear(high_spring, travel, obstacle, "Released spring travel")
    return {"land_mm": [p.LAND_W, p.LAND_D, p.ENGAGE-p.LEAD_H],
            "locked_translation_probe_mm": p.DIM, "engagement_mm": p.ENGAGE, "tooth_lift_mm": lift, "tab_lift_mm": finger_lift,
            "withdrawal_x_mm": travel[0], "release_direction": "+Z"}


def _arm_release(clip, left, profile, obstacles):
    x = clips.clip_x(left, p.ARM_X + profile["shift"], p.ARM_W)
    front = profile["arm_y"] - p.ARM_T
    top = profile["underside"] + p.NOSE + p.HOOK
    root = clips.ARM_FLEX_ROOT
    mask = box(x, front - .01, root, p.ARM_W, p.ARM_T + p.HOOK + .02, top - root)
    arm = clip.common(mask)
    require(arm.Volume > p.NOISE, "Missing hub flex arm")
    slope = p.HOOK / (profile["underside"] - root)
    flex = App.Matrix()
    flex.A23, flex.A24 = -slope, slope * root
    relaxed = clip.cut(mask)
    released = arm.transformGeometry(flex)
    # This prism bounds the full intermediate flexure travel at the root and tip.
    cone = box(x, front - slope * (top - root), root,
               p.ARM_W, p.ARM_T + p.HOOK + slope * (top - root), top - root)
    # Front access to the full width of the grip above both the shoe and index tongue.
    approach = box(x, -10., top-12., p.ARM_W, front+10., 12.)
    clear(approach, clip, "Front grip of resting hub arm")
    for obstacle in obstacles:
        clear(approach, obstacle, "Front grip with neighboring devices installed")
        clear(cone, obstacle, "Arm flex corridor")
    clear(released, relaxed, "Arm release against restrained root")
    return _compound((relaxed, released))


def _hub_checks(profile, left, right, rack, bridge, upper_drives):
    d, h, length = profile["depth"], profile["height"], profile["length"]
    z = p.BASE
    x = p.CX - length / 2
    physical = (rack, left, right, bridge, *upper_drives)
    released = (
        _arm_release(left, True, profile, (rack, right, bridge, *upper_drives)),
        _arm_release(right, False, profile, (rack, left, bridge, *upper_drives)),
    )
    center_y = profile["center_y"]
    catches = []
    floor = box(x - p.END_PLAY, profile["arm_y"], 0,
                length + 2*p.END_PLAY, d + 2*p.FACE, p.BASE)
    filled(rack, floor, "Unobstructed continuous hub floor")
    for clip, is_left in ((left, True), (right, False)):
        stop = box(clips.clip_x(is_left, profile["stop_x"], p.END_T),
                   p.WALL_Y - p.FACE - p.END_D, z, p.END_T, p.END_D, p.END_H)
        filled(clip, stop, "Hub end stop")
        hook_x = clips.clip_x(is_left, p.ARM_X + profile["shift"], p.ARM_W)
        hook = box(hook_x, profile["arm_y"], profile["underside"],
                   p.ARM_W, p.HOOK, p.NOSE)
        filled(clip, hook, "Hook catch dimensions")
        catches.append(clip.common(hook))
        radii = [face.Surface.Radius for face in clip.Faces
                 if isinstance(face.Surface, Part.Cylinder)]
        require(any(abs(radius - p.ROOT) <= p.DIM for radius in radii),
                "Missing round on the outside of the arm root")

    overlap = []
    for y, expected in ((profile["arm_y"], p.HOOK),
                        (center_y - d/2, p.HOOK - p.FACE),
                        (p.WALL_Y - d, p.HOOK - 2*p.FACE)):
        for lead in (-p.END_PLAY, p.END_PLAY):
            hub = box(x + lead, y, z, length, d, h)
            for obstacle in physical:
                clear(hub, obstacle, "Seated hub extreme")
            stop_clip = left if lead < 0 else right
            blocked(move(hub, dx=lead), stop_clip, "Hub end stop prevents lengthwise motion")
            port_face = box(x + lead, y, profile["underside"], length, d, p.NOSE)
            for clip, catch in zip((left, right), catches):
                blocked(move(hub, dz=p.V_PLAY + .1), clip, "Hook prevents vertical lift")
                section = bounds(catch.common(port_face))
                overlap.append(near(section[4] - section[1], expected, "Hook overlap"))
    near(profile["underside"] - z - h, p.V_PLAY, "Hub vertical play")
    fitted_span = box(x - p.END_PLAY, profile["arm_y"], z,
                      length + 2*p.END_PLAY, d + 2*p.FACE, h)
    for obstacle in (rack, bridge, *upper_drives, *released):
        sweep_clear(fitted_span, (0, 0, h + p.NOSE + p.HOOK + 2), obstacle,
                    "Full hub vertical insertion and release")

    opening = length - 12
    plug_w, plug_d = p.PLUG
    near(p.FRONT - center_y, 7.8 if d == 9. else 7.3, "Guide distance from hub centerline")
    for n in range(4):
        px = x + 6 + opening * (n + .5) / 4
        plug = box(px - plug_w/2, center_y - plug_d/2, z + h, plug_w, plug_d, plug_d)
        for obstacle in physical:
            sweep_clear(plug, (0, 0, h), obstacle, "Illustrative vertical plug approach")
    open_span = box(x + 6, profile["arm_y"], z + h, opening, d + 2*p.FACE, h)
    for obstacle in physical:
        clear(open_span, obstacle, "Central upward-facing access")
    for left_end in (True, False):
        face_x = x + p.END_PLAY if left_end else x + length - p.END_PLAY
        reach = p.W
        end = box(face_x - reach if left_end else face_x, profile["arm_y"], z + p.END_H,
                  reach, d + 2*p.FACE, h - p.END_H)
        for obstacle in physical:
            clear(end, obstacle, "Hub end connector approach above the stops")
    return {"length_mm": length, "depth_mm": d, "height_mm": h, "open_span_mm": opening,
            "hook_overlap_mm": sorted(set(round(value, 6) for value in overlap)), "arm_travel_mm": p.HOOK,
            "arm_release_direction": "-Y", "root_radius_mm": p.ROOT,
            "vertical_play_mm": p.V_PLAY, "end_play_mm": 2*p.END_PLAY,
            "plug_housing_assumption_mm": list(p.PLUG),
            "plug_guide_clearance_mm": p.FRONT - center_y - plug_d/2,
            "clip_print_normal_axis": "X", "physical_plug_and_snap_evidence": "pending"}


def check(shapes, alternate):
    """Check all qualified indexes with bridge at its modeled shelf placement."""
    rack = shapes["Rack"]
    bridge = _compound(move(shapes[name], dz=-p.RISE) for name in p.BODIES[3:])
    upper_drives = drives()
    nominal_shift = p.INDEX[-1] if alternate else p.INDEX[0]
    cases = p.PROFILES[-1:] if alternate else p.PROFILES[:3]
    results = {}
    for dimensions in cases:
        profile = p.profile(*dimensions)
        offset = profile["shift"] - nominal_shift
        left = move(shapes["ClipLeft"], dx=offset)
        right = move(shapes["ClipRight"], dx=-offset)
        clear(left, right, "Independently locked shoes")
        for clip in (left, right):
            clear(clip, rack, "Seated clip on rack")
            clear(clip, bridge, "Seated clip on raised rack")
            require(bounds(clip)[2] >= 0., "Clip extends through standalone shelf")
        evidence = _hub_checks(profile, left, right, rack, bridge, upper_drives)
        evidence["left"] = _rigid_release(left, True, profile, (rack, bridge), right)
        evidence["right"] = _rigid_release(right, False, profile, (rack, bridge), left)
        results[str(dimensions[0])] = evidence
    return {"alternate": alternate, "cases": results}
