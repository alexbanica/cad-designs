"""Conservative one-axis flex and rigid approach checks for snap catches."""

from dataclasses import dataclass

import FreeCAD as App
import Part

from stabilizers.fit_checks import _bounds, _intersection, _travel, _vector
from stabilizers.parameters import (
    BRACE_GRIP_HEIGHT, BRACE_LATCH_AXIAL_CLEARANCE, BRACE_LATCH_OVERLAP, BRACE_SIDE_CLEARANCE,
    BRACE_SPRING_ROOT_OVERLAP, BRACE_TIE_GRIP_END, BRACE_TIE_GRIP_LIP, BRACE_TIE_GRIP_START,
    CLIP_GUIDE_GAP_MM, CLIP_HOOK_RETURN_MM,
    LOCK_CATCH_HEIGHT, LOCK_CATCH_RETURN_OVERLAP, LOCK_SPRING_BOTTOM,
    LOCK_SPRING_ROOT_BOTTOM, LOCK_CATCH_SIDE_CLEARANCE, LOCK_RELEASE_TAB_WIDTH,
    CLIP_RELEASE_EXTENSION_MM,
)

MARGIN_MM = 0.12
BBOX_PADDING = 0.01
FINGER_APPROACH_MM = 12
FINGER_WITNESS_MM = 6


@dataclass(frozen=True)
class Bend:
    """One separated spring region, attached at the root plane."""

    window: tuple
    coordinate: int
    motion: int
    root: float
    full: float
    opening: float


def _clip_window(shape, axis_windows):
    limits = [(low - BBOX_PADDING, high + BBOX_PADDING) for low, high in _bounds(shape)]
    for axis, (low, high) in axis_windows.items():
        a, b = limits[axis]
        limits[axis] = (max(a, low), min(b, high))
    start = App.Vector(*(low for low, _ in limits))
    return Part.makeBox(*(high - low for low, high in limits), start)


def _branch(shape, bend):
    cut = _clip_window(shape, dict(bend.window))
    branch = shape.common(cut)
    if not branch.Solids:
        raise ValueError("The chosen spring window does not intersect the native solid")
    if bend.coordinate == bend.motion:
        raise ValueError("A shear motion must use distinct displacement and root coordinates")
    limits = _bounds(branch)
    axis_limits = limits[bend.coordinate]
    if not axis_limits[0] - 1e-6 <= bend.full <= axis_limits[1] + 1e-6:
        raise ValueError("The full deflection plane lies outside the spring")
    spring_to_full = ({bend.coordinate: (-1e6, bend.full)} if bend.full < bend.root
                      else {bend.coordinate: (bend.full, 1e6)})
    tip = branch.common(_clip_window(branch, spring_to_full))
    spring = branch.cut(tip)
    if not tip.Solids or not spring.Solids:
        raise ValueError("Spring root and moving tip must have distinct positive solids")
    scale = bend.opening / (bend.full - bend.root)
    matrix = App.Matrix()
    setattr(matrix, f"A{bend.motion + 1}{bend.coordinate + 1}", scale)
    setattr(matrix, f"A{bend.motion + 1}4", -scale * bend.root)
    opened_tip = tip.copy()
    opened_tip.translate(_vector(bend.motion, bend.opening))
    opened_spring = spring.transformGeometry(matrix)
    return cut, branch, [opened_tip, opened_spring]


def _release(name, shape, bends, obstacles, withdrawal_axis, withdrawal_direction, stroke):
    remaining = shape
    moving = []
    travel = []
    sections = []
    for index, bend in enumerate(bends, start=1):
        cut, branch, opened = _branch(remaining, bend)
        remaining = remaining.cut(cut)
        root_faces = []
        for face in branch.Faces:
            root_low, root_high = _bounds(face)[bend.coordinate]
            if abs(root_low - bend.root) < 1e-6 and abs(root_high - bend.root) < 1e-6:
                root_faces.append(face)
        area = sum(face.common(remaining).Area for face in root_faces)
        sections.append({"root_area_mm2": area, "spring_length_mm": abs(bend.full - bend.root)})
        moving.extend(opened)
        # Each point moves only along this axis and by at most opening. The
        # exact translation sweep of the original branch encloses the flex.
        travel.append(_travel(
            {f"{name} spring {index}": branch}, obstacles, bend.motion,
            1 if bend.opening > 0 else -1, abs(bend.opening),
        ))
    opened = remaining.fuse(moving).removeSplitter()
    is_connected = opened.isValid() and len(opened.Solids) == 1
    if not is_connected:
        return {"passed": False, "reason": "The modeled opened catch is not a valid single solid.",
                "flex_envelopes": travel, "sections": sections}
    withdrawal = _travel(
        {name: opened}, obstacles, withdrawal_axis, withdrawal_direction, stroke,
    )
    return {
        "passed": all(item.get("clear_through_limit", False) for item in travel)
        and withdrawal.get("clear_through_limit", False)
        and all(item["root_area_mm2"] > 0 for item in sections),
        "flex_envelopes": travel,
        "opened_withdrawal": withdrawal,
        "sections": sections,
        "modeled_states": ["relaxed", "linear spring opening", "fully opened",
                           "straight translation while held open", "reverse latch and release"],
        "total_openings_mm": [abs(bend.opening) for bend in bends],
    }


def _finger_access(x, y, z, right, obstacles):
    """Check a chosen fingertip envelope approaching the exterior tab."""
    offset = 0 if right else -FINGER_APPROACH_MM
    half = FINGER_WITNESS_MM / 2
    corridor = Part.makeBox(FINGER_APPROACH_MM, FINGER_WITNESS_MM, FINGER_WITNESS_MM,
                            App.Vector(x + offset, y - half, z - half))
    hits = {name: _intersection(corridor, shape) for name, shape in obstacles.items()}
    hits = {name: volume for name, volume in hits.items() if volume > 1e-6}
    return {"clear": not hits, "corridor_mm": [FINGER_APPROACH_MM, FINGER_WITNESS_MM,
                                                FINGER_WITNESS_MM],
            "interference_mm3": hits}

def _shift(shape, amount):
    result = shape.copy()
    result.translate(App.Vector(0, 0, amount))
    return result


def _local_end(corner, rack):
    rear, right = corner.startswith("R"), corner.endswith("R")
    return rear, right, rack.seats[rear]


def check_rail_flex(rack, kit, base, shapes):
    checks = {}
    obstacles = base | shapes
    for name in (item for item in shapes if item.startswith("RailLock")):
        rear, right, seat = _local_end(name[-2:], rack)
        inward = -1 if rear else 1
        limit_y = seat + inward * (rack.rail / 2 + 1)
        y_range = (limit_y, 1e6) if inward > 0 else (-1e6, limit_y)
        spring = Bend(((1, y_range), (2, (-1e6, LOCK_SPRING_ROOT_BOTTOM))),
                      2, 1, LOCK_SPRING_ROOT_BOTTOM, LOCK_SPRING_BOTTOM + LOCK_CATCH_HEIGHT,
                      inward * (LOCK_CATCH_RETURN_OVERLAP + MARGIN_MM))
        # The clips and brace can stay on the same level. The clip below can
        # be present, so include its upper hooks in the rail-lock work area.
        neighboring = obstacles | {f"lower {key}": _shift(value, -rack.pitch)
                                   for key, value in shapes.items() if key.startswith("StackClip")}
        neighboring.pop(name)
        checks[name] = _release(name, shapes[name], [spring], neighboring,
                                0, 1 if right else -1, rack.side + 3)
        tab_y = seat + inward * (rack.foot - rack.seats[0] + LOCK_CATCH_SIDE_CLEARANCE
                                 - LOCK_RELEASE_TAB_WIDTH / 2)
        tab_z = LOCK_SPRING_BOTTOM + LOCK_CATCH_HEIGHT / 2
        x = rack.width + kit.exterior_projection if right else -kit.exterior_projection
        access = _finger_access(x, tab_y, tab_z, right, neighboring)
        checks[name]["finger_access"] = access
        checks[name]["passed"] &= access["clear"]
    return checks


def check_clip_flex(rack, kit, base, shapes):
    checks = {}
    obstacles = base | {f"upper {name}": _shift(shape, rack.pitch) for name, shape in base.items()}
    for name, shape in shapes.items():
        if name.startswith("StackClip"):
            obstacles[name] = shape
        else:
            obstacles[name] = shape
            obstacles[f"upper {name}"] = _shift(shape, rack.pitch)
    for name in (item for item in shapes if item.startswith("StackClip")):
        rear, right, _ = _local_end(name[-2:], rack)
        inward = -1 if right else 1
        rack_edge = rack.width if right else 0
        anchor = rack_edge - inward * CLIP_GUIDE_GAP_MM
        projected = rack_edge + inward * (rack.side - CLIP_GUIDE_GAP_MM)
        x_window = (-1e6, anchor) if right else (anchor, 1e6)
        corner_post_edge = rack.post + CLIP_GUIDE_GAP_MM
        y_window = (-1e6, rack.depth - corner_post_edge) if rear else (corner_post_edge, 1e6)
        openings = CLIP_HOOK_RETURN_MM + MARGIN_MM
        bends = [
            Bend(((0, x_window), (1, y_window), (2, z_window)),
                 0, 2, anchor, projected, sign * openings)
            for z_window, sign in (((-1e6, kit.clip_lower_z + CLIP_HOOK_RETURN_MM + 0.1), -1),
                                   ((kit.clip_upper_z - CLIP_HOOK_RETURN_MM - 0.1, 1e6), 1))
        ]
        neighbors = {key: value for key, value in obstacles.items() if key != name}
        checks[name] = _release(name, shapes[name], bends, neighbors, 0,
                                1 if right else -1, rack.side + 4)
        tab_y = kit.clip_front_end + CLIP_RELEASE_EXTENSION_MM / 2
        if rear:
            tab_y = rack.depth - tab_y
        x = rack_edge - inward * kit.exterior_projection
        access = [_finger_access(x, tab_y, z, right, neighbors)
                  for z in (kit.clip_lower_z - 1, kit.clip_upper_z + 1)]
        checks[name]["finger_access"] = access
        checks[name]["passed"] &= all(item["clear"] for item in access)
    return checks


def check_brace_flex(rack, kit, base, shapes):
    name = "RearStabilizer"
    neighbors = base | {key: value for key, value in shapes.items() if key.startswith("RailLock")}
    post_bends = []
    tie_bends = []
    access = []
    for right in (False, True):
        # Both capped cross sections pass the rear post as the entire brace
        # withdraws. The four short catches clear the near face of each post.
        sign = 1 if right else -1
        x_window = (rack.width - 1.5, 1e6) if right else (-1e6, 1.5)
        for center in kit.brace_grip_heights:
            height = BRACE_GRIP_HEIGHT / 2
            root = kit.brace_span_y + BRACE_SPRING_ROOT_OVERLAP
            tip = rack.depth - rack.post - BRACE_LATCH_AXIAL_CLEARANCE
            amount = BRACE_LATCH_OVERLAP + BRACE_SIDE_CLEARANCE + MARGIN_MM
            post_bends.append(Bend(((0, x_window), (1, (-1e6, root)),
                               (2, (center - height, center + height))),
                              1, 0, root, tip, sign * amount))
        root = kit.brace_span_y
        tie_bends.append(Bend(((0, x_window), (1, (-1e6, root)), (2, (150, 174))),
                          1, 0, root, BRACE_TIE_GRIP_END, sign * (BRACE_TIE_GRIP_LIP + MARGIN_MM)))
        x = rack.width + kit.exterior_projection if right else -kit.exterior_projection
        for z in kit.brace_grip_heights:
            access.append(_finger_access(x, rack.depth - rack.post - 1.5, z, right, neighbors))
    post_stroke = 10.0
    stroke = rack.depth - BRACE_TIE_GRIP_START + 1
    post_release = _release(name, shapes[name], post_bends, neighbors, 1, 1, post_stroke)
    withdrawn = shapes[name].copy()
    withdrawn.translate(App.Vector(0, post_stroke, 0))
    offset_tie_bends = [
        Bend(tuple((axis, (low + post_stroke, high + post_stroke)) if axis == 1
                   else (axis, (low, high)) for axis, (low, high) in bend.window),
             bend.coordinate, bend.motion, bend.root + post_stroke, bend.full + post_stroke,
             bend.opening)
        for bend in tie_bends
    ]
    tie_release = _release(name, withdrawn, offset_tie_bends, neighbors,
                           1, 1, stroke - post_stroke)
    for right in (False, True):
        x = rack.width + kit.exterior_projection if right else -kit.exterior_projection
        y = (BRACE_TIE_GRIP_START + BRACE_TIE_GRIP_END) / 2 + post_stroke
        access.append(_finger_access(x, y, rack.pitch - rack.post / 2, right, neighbors))
    return {"passed": post_release["passed"] and tie_release["passed"]
            and all(item["clear"] for item in access), "post_release": post_release,
            "tie_release_after_post_clearance": tie_release,
            "finger_access": access}
