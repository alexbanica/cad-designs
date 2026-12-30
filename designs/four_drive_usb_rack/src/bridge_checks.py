"""Model checks for shelf support, captured joints and independent drive access."""

import parameters as p
from components import bridge as b
from geometry import blocked, bounds, box, clear, drives, filled, move, near, require, sweep_clear


FRAMES = ("FrameLeft", "FrameRight")
BARS = ("BarFront", "BarRear")


def _bridge_bounds(parts):
    left, right, front, rear = (parts[name] for name in (*FRAMES, *BARS))
    for frame, outside, inside in ((left, p.LEFT-p.FRAME_W, p.LEFT),
                                  (right, p.RIGHT+p.FRAME_W, p.RIGHT)):
        measured = bounds(frame)
        near(measured[0 if outside < inside else 3], outside, "frame outer edge")
        near(measured[1], p.FOOT_Y, "foot front")
        near(measured[4], p.FOOT_Y+p.FOOT, "foot rear")
        near(measured[2], 0, "frame bed datum")
        x = min(outside, inside)
        filled(frame, box(x, p.FOOT_Y, 0, p.FRAME_W, p.FOOT, p.FOOT_H), "full shelf foot")
    for bar, y in zip((front, rear), p.BAR_Y):
        measured = bounds(bar)
        near(measured[0], p.LEFT-p.FRAME_W, "bar left edge")
        near(measured[3], p.RIGHT+p.FRAME_W, "bar right edge")
        near(measured[2], p.BAR_Z, "bar bearing underside")
        filled(bar, box(0, y, p.BAR_Z, p.W, p.BAR_D, p.BAR_H), "rack bearing beam")
    return {"width_mm": bounds(right)[3]-bounds(left)[0], "seating_z_mm": p.RISE}


def _key_joints(parts):
    results = {}
    for bar_name, y in zip(BARS, p.BAR_Y):
        bar = parts[bar_name]
        joints = {}
        for frame_name, (inner, inward) in zip(FRAMES, b.frame_positions()):
            frame = parts[frame_name]
            key_x = b.key_x(inner, inward)
            clear(bar, frame, "bar installed on frame")
            # Verify contiguous shoulder material on both sides of the actual socket.
            shoulder_x = min(inner, inner-inward*p.FRAME_W)
            skin = .1
            for x in (shoulder_x, key_x+b.KEY_W):
                for shape, z in ((frame, p.BAR_Z-skin), (bar, p.BAR_Z)):
                    filled(shape, box(x, y, z, b.KEY_X, p.BAR_D, skin), "bar shoulder")
            pry = b.NOSE_PLAY+.1
            lift = blocked(move(bar, dz=pry), frame, "locked bar lift")
            shear = {axis: blocked(move(bar, dx=dx, dy=dy), frame, f"key {axis}")
                     for axis, dx, dy in (("+X", p.JOINT+.1, 0),
                                         ("-X", -p.JOINT-.1, 0),
                                         ("+Y", 0, p.JOINT+.1),
                                         ("-Y", 0, -p.JOINT-.1))}
            ky = y+b.KEY_Y
            head_z = p.RISE+b.NOSE_PLAY
            key_head = frame.common(box(key_x, ky-b.LOCK_TRAVEL, head_z,
                                        b.KEY_W, b.KEY_D+b.LOCK_TRAVEL, 4))
            require(key_head.Volume > p.NOISE, "missing bar latch head")
            near(ky-bounds(key_head)[1], p.ENGAGE, "bar key hook projection")
            release = b.LOCK_TRAVEL
            root = p.BAR_Z+b.KEY_BASE_H
            arm_y = ky+p.JOINT
            arm_width = b.KEY_W-2*p.JOINT
            stem = box(key_x+p.JOINT, arm_y, root, arm_width,
                       p.ROOT+b.KEY_T+release, head_z-root)
            clear(stem, bar, "bar key stem flex space")
            clear(stem, frame.cut(box(key_x+p.JOINT, arm_y, root, arm_width,
                                       p.ROOT+b.KEY_T, head_z-root)),
                  "key flex space before rigid guide")
            sweep_clear(key_head, (0, release, 0), bar, "bar key head flex path")
            released_head = move(key_head, dy=release)
            fixed = frame.cut(key_head)
            clear(released_head, fixed, "bar key head return space")
            sweep_clear(bar, (0, 0, p.BAR_H+4), fixed, "released bar withdrawal")
            sweep_clear(bar, (0, 0, p.BAR_H+4), released_head, "withdrawal past released key")
            joints[frame_name] = {"shoulder_strip_width_mm": b.KEY_X,
                                  "locked_lift_overlap_mm3": lift,
                                  "shear_overlap_mm3": shear,
                                  "lock_travel_mm": release,
                                  "lock_direction": "+Y"}
        results[bar_name] = joints
    clear(parts[BARS[0]], parts[BARS[1]], "front and rear beam separation")
    return results


def _rack_release(parts, rack, clips):
    results = {}
    lift_travel = max(bounds(shape)[5] for shape in parts.values())-p.RISE+1
    for name in (*FRAMES, *BARS):
        obstacle = parts[name]
        for upper in (rack, *clips):
            clear(upper, obstacle, f"seated upper assembly / {name}")
        if name in BARS:
            sweep_clear(rack, (0, 0, lift_travel), obstacle, f"rack lift past {name}")
            continue
        i = FRAMES.index(name)
        inner, inward = b.frame_positions()[i]
        pry = b.NOSE_PLAY+.1
        lift = blocked(move(rack, dz=pry), obstacle, f"{name} captures base")
        x = min(inner-b.CATCH_T*inward-2*inward, inner+b.CATCH_REACH*inward)
        z = p.RISE+p.BASE+b.NOSE_PLAY
        head = obstacle.common(box(x, b.CATCH_Y, z, b.CATCH_REACH+b.CATCH_T+4,
                                   b.CATCH_D, 10))
        require(head.Volume > p.NOISE, "missing rack latch head")
        measured = bounds(head)
        overlap = measured[3] if inward == 1 else p.W-measured[0]
        near(overlap, p.ENGAGE, "rack catch hook projection")
        sweep_clear(head, (-inward*b.CATCH_TRAVEL, 0, 0), rack, "rack catch head flex path")
        stem_max = b.CATCH_X+b.CATCH_T+p.ROOT
        stem_min = b.CATCH_X-b.CATCH_TRAVEL
        stem_x = min(inner+inward*stem_min, inner+inward*stem_max)
        stem = box(stem_x, b.CATCH_Y, p.BAR_Z, stem_max-stem_min, b.CATCH_D, z-p.BAR_Z)
        for upper in (rack, *clips):
            clear(stem, upper, "rack catch rooted stem flex space")
        released_head = move(head, dx=-inward*b.CATCH_TRAVEL)
        fixed = obstacle.cut(head)
        clear(released_head, fixed, "rack catch return space")
        sweep_clear(rack, (0, 0, lift_travel), fixed, "rack withdrawal past fixed frame")
        sweep_clear(rack, (0, 0, lift_travel), released_head, "rack withdrawal past released catch")
        results[name] = {"locked_lift_overlap_mm3": lift,
                         "catch_travel_mm": b.CATCH_TRAVEL,
                         "catch_direction": "-X" if inward == 1 else "+X"}
    for name, dx, dy in (("FrameLeft", -p.SLIDE-.1, 0),
                         ("FrameRight", p.SLIDE+.1, 0),
                         ("BarFront", 0, -p.SLIDE-.1),
                         ("BarRear", 0, p.SLIDE+.1)):
        results.setdefault(name, {})["horizontal_capture_mm3"] = blocked(
            move(rack, dx=dx, dy=dy), parts[name], f"rack locator {name}")
    # Upper clips move on an uninterrupted rail above the base. Verify the
    # whole relevant forward sweep volume, including both ends and both pairs.
    clip_boxes = [bounds(clip) for clip in clips]
    low_y = min(bound[1] for bound in clip_boxes)
    high_y = max(bound[4] for bound in clip_boxes)
    low_z = min(bound[2] for bound in clip_boxes)
    high_z = max(bound[5] for bound in clip_boxes)
    passage = box(p.LEFT-p.FRAME_W-p.W, low_y, low_z, p.BRIDGE_W+2*p.W,
                  high_y-low_y, high_z-low_z)
    for name, shape in parts.items():
        clear(passage, shape, f"clip sweep past {name}")
        for lo_x, lo_y, lo_z, hi_x, hi_y, hi_z in clip_boxes:
            lift_envelope = box(lo_x, lo_y, lo_z, hi_x-lo_x, hi_y-lo_y, hi_z-lo_z+lift_travel)
            clear(lift_envelope, shape, f"installed clip lift past {name}")
    results["clear_lift_travel_mm"] = lift_travel
    results["locator_play_per_face_mm"] = p.SLIDE
    return results


def _desktop_access(parts, rack, clips):
    lower = [box(x, p.LOWER_Y, 0, *p.DESKTOP) for x in p.LOWER_X]
    obstacles = (*parts.values(), rack, *clips)
    depth = p.DESKTOP[1]
    width = p.DESKTOP[0]
    travel = depth + 1
    for i, (x, device) in enumerate(zip(p.LOWER_X, lower)):
        air_prism = box(x, p.LOWER_Y, 0, width, depth, p.BAR_Z)
        withdrawal = box(x, p.LOWER_Y-travel, 0, width, depth+travel, p.DESKTOP[2])
        rear_approach = box(x, p.LOWER_Y+depth, 0, width, 15, p.DESKTOP[2])
        for shape in (*obstacles, lower[1-i]):
            clear(air_prism, shape, "lower drive and air prism")
            clear(withdrawal, shape, "independent desktop withdrawal")
            clear(rear_approach, shape, "rear cable approach")
    side_airflow = box(p.LEFT-p.FRAME_W-1, p.BAR_D, p.DESKTOP[2],
                      p.BRIDGE_W+2, p.D-2*p.BAR_D, p.BAR_Z-b.RAIL_H-p.DESKTOP[2])
    for shape in obstacles:
        clear(side_airflow, shape, "side airflow opening")
    return {"lower_side_gaps_mm": [p.LOWER_X[0]-p.LEFT, p.RIGHT-p.LOWER_X[1]-width],
            "drive_gap_mm": p.LOWER_X[1]-p.LOWER_X[0]-width,
            "vent_gap_mm": p.BAR_Z-p.DESKTOP[2], "withdrawal_travel_mm": travel,
            "rear_approach_checked_mm": 15,
            "foot_end_projection_mm": (depth-p.FOOT)/2}


def _balance(parts, rack, clips, alternate):
    def plastic(shapes):
        return [(shape.Volume*p.DENSITY, shape.CenterOfMass) for shape in shapes]

    def center(loads, support):
        mass = sum(m for m, _ in loads)
        x = sum(m*pos.x for m, pos in loads)/mass
        y = sum(m*pos.y for m, pos in loads)/mass
        xmin, ymin, xmax, ymax = support
        margin = min(x-xmin, y-ymin, xmax-x, ymax-y)
        require(margin > 0, "projected mass center outside shelf support")
        return {"center_xy_mm": [x, y], "margin_mm": margin, "mass_g": mass}

    bridge = plastic(parts.values())
    raised = (p.LEFT-p.FRAME_W, p.FOOT_Y, p.RIGHT+p.FRAME_W, p.FOOT_Y+p.FOOT)
    base = (0, 0, p.W, p.D)
    upper = plastic((rack, *clips))
    drive_loads = [(p.DRIVE_G, shape.CenterOfMass) for shape in drives()]
    results = {"bare_bridge": center(bridge, raised)}
    profiles = p.PROFILES[-1:] if alternate else p.PROFILES[:3]
    for label, loads, support in (("standalone", upper, base), ("raised", bridge+upper, raised)):
        cases = {"empty_rack": center(loads, support)}
        for length, depth, height in profiles:
            profile = p.profile(length, depth, height)
            hub = box(p.CX-length/2, profile["center_y"]-depth/2, p.BASE,
                      length, depth, height)
            common_loads = loads+[(p.HUB_G, hub.CenterOfMass)]
            for case, devices in (("all_bays", drive_loads),
                                  ("left_bay", drive_loads[:1]), ("right_bay", drive_loads[-1:])):
                cases[f"{case}_{int(length)}"] = center(common_loads+devices, support)
        results[label] = cases
    results["assumptions"] = {"plastic_g_mm3": p.DENSITY, "portable_g": p.DRIVE_G,
                              "hub_g": p.HUB_G, "limits": "Static nominal volumes and device centers. "
                              "Desktop masses, infill, dynamic forces and cable loads are excluded."}
    return results


def check(shapes, alternate):
    """Check shelf-coordinate bridge shapes against a rack-local upper assembly."""
    parts = {name: shapes[name] for name in (*FRAMES, *BARS)}
    rack = move(shapes["Rack"], dz=p.RISE)
    clips = [move(shapes[name], dz=p.RISE) for name in ("ClipLeft", "ClipRight")]
    dimensions = _bridge_bounds(parts)
    lower_depth = p.DESKTOP[1]
    loaded_top = max(bounds(shape)[5] for shape in drives(p.RISE))
    near(loaded_top, p.RISE+p.BASE+p.DRIVE[2], "installed device top")
    dimensions["loaded_envelope_mm"] = [dimensions["width_mm"], lower_depth, loaded_top]
    return {"dimensions": dimensions, "key_joints": _key_joints(parts),
            "rack_release": _rack_release(parts, rack, clips),
            "desktop_access": _desktop_access(parts, rack, clips),
            "static_balance": _balance(parts, rack, clips, alternate)}
