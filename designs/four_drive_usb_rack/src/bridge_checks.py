"""Model checks for shelf support, captured joints and independent drive access."""

import parameters as p
from components import bridge as b
from geometry import blocked, bounds, box, clear, drives, filled, move, near, require, sweep_clear


FRAMES = p.FRAMES
BARS = p.BARS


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
    left_edge, right_edge = bounds(left)[0], bounds(right)[3]
    return {"width_mm": near(right_edge-left_edge, p.BRIDGE_W, "bridge width"),
            "shelf_footprint_mm": [right_edge-left_edge, p.FOOT],
            "foot_contact_area_each_mm2": p.FRAME_W*p.FOOT,
            "seating_z_mm": p.RISE}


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
            clear(move(bar, dz=b.NOSE_PLAY), frame, "bar free lift before latch contact")
            lift = blocked(move(bar, dz=pry), frame, "locked bar lift")
            for dx, dy in ((p.JOINT, 0), (-p.JOINT, 0), (0, p.JOINT), (0, -p.JOINT)):
                clear(move(bar, dx=dx, dy=dy), frame, "key socket play")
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
            sweep_clear(key_head, (0, release, 0), fixed, "bar key head return space")
            travel = (0, 0, p.BAR_H+4)
            sweep_clear(bar, travel, fixed, "released bar insertion and withdrawal")
            sweep_clear(bar, travel, released_head, "motion past released key")
            other_frame = parts[FRAMES[1-FRAMES.index(frame_name)]]
            clear(stem, other_frame, "bar key flexure past opposite frame")
            joints[frame_name] = {"shoulder_strip_width_mm": b.KEY_X,
                                  "locked_lift_overlap_mm3": lift,
                                  "shear_overlap_mm3": shear,
                                  "socket_play_per_face_mm": p.JOINT,
                                  "head_engagement_mm": p.ENGAGE,
                                  "insertion_and_withdrawal_mm": travel[2],
                                  "lock_travel_mm": release,
                                  "lock_direction": "+Y"}
        results[bar_name] = joints
    clear(parts[BARS[0]], parts[BARS[1]], "front and rear beam separation")
    return results


def _rack_locators(parts, rack):
    """Measure the locating faces and verify the rack can reach every stop."""
    results = {}
    for name, (inner, inward) in zip(FRAMES, b.frame_positions()):
        faces = []
        x = min(inner-inward*p.FRAME_W, inner+inward*abs(p.LEFT))
        for y in b.CHEEK_Y:
            cheek = parts[name].common(box(x, y, p.RISE, p.FRAME_W+abs(p.LEFT),
                                          b.CHEEK_D, b.CHEEK_H))
            require(cheek.Volume > p.NOISE, f"{name}: missing locating cheek")
            measured = bounds(cheek)
            near(measured[1], y, f"{name}: cheek position")
            near(measured[4], y+b.CHEEK_D, f"{name}: cheek depth")
            gap = -measured[3] if inward == 1 else measured[0]-p.W
            faces.append(near(gap, p.SLIDE, f"{name}: side locator clearance"))
        results[name] = {"play_mm": faces}
    for name, front in zip(BARS, (True, False)):
        bar = parts[name]
        x = p.CX-b.LOCATOR_W/2
        y = -p.SLIDE-b.LOCATOR_T if front else p.D
        locator = bar.common(box(x, y, p.RISE, b.LOCATOR_W, p.SLIDE+b.LOCATOR_T,
                                 p.BASE))
        require(locator.Volume > p.NOISE, f"{name}: missing end locator")
        measured = bounds(locator)
        near(measured[5], p.RISE+b.LOCATOR_H, f"{name}: end locator height")
        gap = -measured[4] if front else measured[1]-p.D
        results[name] = {"play_mm": [near(gap, p.SLIDE, f"{name}: end clearance")]}

    for name, dx, dy in ((FRAMES[0], -p.SLIDE, 0), (FRAMES[1], p.SLIDE, 0),
                         (BARS[0], 0, -p.SLIDE), (BARS[1], 0, p.SLIDE)):
        for obstacle in parts.values():
            sweep_clear(rack, (dx, dy, 0), obstacle, f"rack play to {name}")
        results[name]["blocked_overtravel_mm3"] = blocked(
            move(rack, dx=dx*1.4, dy=dy*1.4), parts[name], f"rack locator {name}")
    return results


def _rack_release(parts, rack):
    results = {}
    lift_travel = max(bounds(shape)[5] for shape in parts.values())-p.RISE+1
    travel = (0, 0, lift_travel)
    for name, y in zip(BARS, p.BAR_Y):
        clear(rack, parts[name], f"rack seated on {name}")
        filled(rack, box(0, y, p.RISE, p.W, p.BAR_D, .1), f"rack bearing on {name}")
        sweep_clear(rack, travel, parts[name], f"rack insertion and withdrawal past {name}")

    for name, (inner, inward) in zip(FRAMES, b.frame_positions()):
        obstacle = parts[name]
        clear(rack, obstacle, f"seated rack / {name}")
        clear(move(rack, dz=b.NOSE_PLAY), obstacle, f"rack free lift to {name} catch")
        lift = blocked(move(rack, dz=b.NOSE_PLAY+.1), obstacle, f"{name} captures base")
        x = min(inner+inward*b.CATCH_X, inner+inward*b.CATCH_REACH)
        z = p.RISE+p.BASE+b.NOSE_PLAY
        head = obstacle.common(box(x, b.CATCH_Y, z, b.CATCH_REACH-b.CATCH_X,
                                   b.CATCH_D, 10))
        require(head.Volume > p.NOISE, f"{name}: missing rack latch head")
        measured = bounds(head)
        near(measured[1], b.CATCH_Y, f"{name}: catch position")
        near(measured[4], b.CATCH_Y+b.CATCH_D, f"{name}: catch depth")
        overlap = measured[3] if inward == 1 else p.W-measured[0]
        near(overlap, p.ENGAGE, f"{name}: rack catch hook projection")
        catch_motion = (-inward*b.CATCH_TRAVEL, 0, 0)
        sweep_clear(head, catch_motion, rack, f"{name}: rack catch head flex path")
        stem_max = b.CATCH_X+b.CATCH_T+p.ROOT
        stem_min = b.CATCH_X-b.CATCH_TRAVEL
        stem_x = min(inner+inward*stem_min, inner+inward*stem_max)
        stem = box(stem_x, b.CATCH_Y, p.BAR_Z, stem_max-stem_min, b.CATCH_D, z-p.BAR_Z)
        clear(stem, rack, f"{name}: rooted stem flex space")
        for other_name, other in parts.items():
            if other_name != name:
                clear(stem, other, f"{name}: stem past {other_name}")
                sweep_clear(head, catch_motion, other, f"{name}: head past {other_name}")
        released_head = move(head, dx=catch_motion[0])
        fixed = obstacle.cut(head)
        sweep_clear(head, catch_motion, fixed, f"{name}: rack catch return space")
        sweep_clear(rack, travel, fixed, f"rack insertion and withdrawal past fixed {name}")
        sweep_clear(rack, travel, released_head, f"rack motion past released {name} catch")
        results[name] = {"locked_lift_overlap_mm3": lift,
                         "engagement_mm": overlap,
                         "catch_travel_mm": b.CATCH_TRAVEL,
                         "catch_direction": "-X" if inward == 1 else "+X"}
    results["insertion_and_withdrawal_mm"] = lift_travel
    return results


def _desktop_access(parts, rack):
    lower = [box(x, p.LOWER_Y, 0, *p.DESKTOP) for x in p.LOWER_X]
    obstacles = (*parts.values(), rack)
    width, depth, height = p.DESKTOP
    travel = depth + 1
    for i, x in enumerate(p.LOWER_X):
        air_prism = box(x, p.LOWER_Y, 0, width, depth, p.BAR_Z)
        withdrawal = box(x, p.LOWER_Y-travel, 0, width, depth+travel, height)
        rear_approach = box(x, p.LOWER_Y+depth, 0, width, 15, height)
        air_out = box(x, p.LOWER_Y-1, height, width, depth+2, p.BAR_Z-height)
        for shape in (*obstacles, lower[1-i]):
            clear(air_prism, shape, "lower drive and air prism")
            clear(withdrawal, shape, "independent desktop withdrawal")
            clear(rear_approach, shape, "rear cable approach")
            clear(air_out, shape, "front and rear airflow exits")
    side_height = p.BAR_Z-b.RAIL_H-height
    side_airflow = box(p.LEFT-p.FRAME_W-1, p.BAR_D, height,
                      p.BRIDGE_W+2, p.D-2*p.BAR_D, side_height)
    for shape in obstacles:
        clear(side_airflow, shape, "left and right airflow exits")
    return {"lower_side_gaps_mm": [p.LOWER_X[0]-p.LEFT, p.RIGHT-p.LOWER_X[1]-width],
            "drive_gap_mm": p.LOWER_X[1]-p.LOWER_X[0]-width,
            "vent_gap_mm": p.BAR_Z-height, "withdrawal_travel_mm": travel,
            "front_and_rear_air_opening_mm": [width, p.BAR_Z-height],
            "left_and_right_air_opening_mm": [p.D-2*p.BAR_D, side_height],
            "rear_approach_checked_mm": 15,
            "foot_end_projection_mm": (depth-p.FOOT)/2}


def _balance(parts, rack):
    def plastic(shapes):
        return [(shape.Volume*p.DENSITY, shape.CenterOfMass) for shape in shapes]

    def center(loads, support):
        mass = sum(m for m, _ in loads)
        x = sum(m*pos.x for m, pos in loads)/mass
        y = sum(m*pos.y for m, pos in loads)/mass
        xmin, ymin, xmax, ymax = support
        margin = min(x-xmin, y-ymin, xmax-x, ymax-y)
        require(margin > 0, "projected mass center outside shelf support")
        return {"center_xy_mm": [x, y], "margin_mm": margin, "mass_g": mass,
                "support_polygon_xy_mm": [[xmin, ymin], [xmax, ymin],
                                           [xmax, ymax], [xmin, ymax]]}

    bridge = plastic(parts.values())
    raised = (p.LEFT-p.FRAME_W, p.FOOT_Y, p.RIGHT+p.FRAME_W, p.FOOT_Y+p.FOOT)
    base = (0, 0, p.W, p.D)
    upper = plastic((rack,))
    drive_loads = [(p.DRIVE_G, shape.CenterOfMass) for shape in drives()]
    results = {"bare_bridge": center(bridge, raised)}
    for label, loads, support in (("standalone", upper, base), ("raised", bridge+upper, raised)):
        results[label] = {case: center(loads+devices, support) for case, devices in (
            ("empty_rack", []), ("all_bays", drive_loads),
            ("left_bay", drive_loads[:1]), ("right_bay", drive_loads[-1:]))}
    results["assumptions"] = {"plastic_g_mm3": p.DENSITY, "portable_g": p.DRIVE_G,
                              "limits": "Static nominal volumes and device centers. "
                              "Desktop masses, infill, dynamic forces and cable loads are excluded."}
    return results


def check(shapes):
    """Check shelf-coordinate bridge shapes against the rack-local upper solid."""
    parts = {name: shapes[name] for name in p.BRIDGE}
    rack = move(shapes["Rack"], dz=p.RISE)
    dimensions = _bridge_bounds(parts)
    loaded_top = max(bounds(shape)[5] for shape in drives(p.RISE))
    near(loaded_top, p.RISE+p.BASE+p.DRIVE[2], "installed device top")
    dimensions["loaded_envelope_mm"] = [dimensions["width_mm"], p.DESKTOP[1], loaded_top]
    return {"dimensions": dimensions, "key_joints": _key_joints(parts),
            "rack_locators": _rack_locators(parts, rack),
            "rack_release": _rack_release(parts, rack),
            "desktop_access": _desktop_access(parts, rack),
            "static_balance": _balance(parts, rack)}
