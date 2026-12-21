"""Inspect native shoe-rack candidates and exports in the FreeCAD console."""
from dataclasses import asdict
from itertools import combinations
from math import isclose, isfinite, sqrt

import FreeCAD as App
import Mesh
import MeshPart
import Part

import parameters as p


FRAME_HISTORY = (
    ("BracedFrame", "Pad"),
    ("StackKeys", "Pad"),
    ("StackSockets", "Pocket"),
    ("RailKeyholes", "Pocket"),
    ("RailHeadRebates", "Pocket"),
)
RAIL_HISTORY = (
    ("HeadedRailPad", "Pad"),
    ("UndersideChannelPocket", "Pocket"),
)
FLOOR_HISTORY = (
    ("GridPanelPad", "Pad"),
    *((f"HoneycombField{index}Pocket", "Pocket") for index in range(1, 5)),
    ("FloorRibsPad", "Pad"),
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def near(actual, expected, message, tolerance=p.LENGTH_TOL):
    require(isclose(actual, expected, abs_tol=tolerance, rel_tol=0),
            f"{message}: expected {expected}, got {actual}")


def near_values(actual, expected, message, tolerance=p.LENGTH_TOL):
    require(len(actual) == len(expected), f"{message}: different number of values")
    for index, (value, target) in enumerate(zip(actual, expected)):
        near(value, target, f"{message} [{index}]", tolerance)


def bounds(box):
    return [box.XMin, box.YMin, box.ZMin, box.XMax, box.YMax, box.ZMax]


def print_shape(shape, name, d):
    """Orient an assembly-space solid on its own plate centered at (128, 128)."""
    oriented = shape.copy()
    zero = App.Vector()
    if name in p.FRAMES:
        angle = 90 if name == "FrameLeft" else -90
        oriented.rotate(zero, App.Vector(0, 1, 0), angle)
    else:
        require(name in (*p.RAILS, p.FLOOR), f"Unknown printable body {name}")
        oriented.rotate(zero, App.Vector(1, 0, 0), 180)
        if name in p.RAILS:
            oriented.rotate(zero, App.Vector(0, 0, 1), 45)
    box = oriented.BoundBox
    oriented.translate(App.Vector(
        (p.BED - box.XMin - box.XMax) / 2,
        (p.BED - box.YMin - box.YMax) / 2,
        -box.ZMin,
    ))
    return oriented


def healthy(obj):
    states = {state.lower() for state in obj.State}
    require(not states.intersection({"invalid", "error", "recompute", "touched", "restore"}),
            f"{obj.Name} failed recompute: {obj.State}")


def solid_shape(shape, description):
    require(not shape.isNull() and shape.isValid(), f"{description} has an invalid shape")
    require(len(shape.Solids) == 1 and isfinite(shape.Volume) and shape.Volume > 0,
            f"{description} must contain one positive solid")


def inspect_sketch(sketch, feature):
    healthy(sketch)
    require(sketch.solve() == 0 and sketch.FullyConstrained and sketch.DoF == 0,
            f"{sketch.Name} does not solve with zero degrees of freedom")
    for diagnostic in ("ConflictingConstraints", "RedundantConstraints",
                       "PartiallyRedundantConstraints", "MalformedConstraints"):
        require(not getattr(sketch, diagnostic), f"{sketch.Name} has {diagnostic}")
    constraints = []
    dimensions = {}
    for index, constraint in enumerate(sketch.Constraints):
        constraints.append([
            constraint.Type, constraint.First, constraint.FirstPos,
            constraint.Second, constraint.SecondPos, constraint.Name,
        ])
        if constraint.Name:
            dimensions[constraint.Name] = sketch.getDatum(index).Value
    require(dimensions and all(isfinite(value) for value in dimensions.values()),
            f"{sketch.Name} lacks finite named dimensions")
    base = sketch.Placement.Base
    return {
        "feature": feature.Name,
        "type": feature.TypeId,
        "sketch": sketch.Name,
        "constraints": constraints,
        "dimensions_mm": dimensions,
        "length_mm": feature.Length.Value,
        "sketch_offset_mm": base.z,
        "sketch_translation_mm": [base.x, base.y, base.z],
        "sketch_expressions": dict(sketch.ExpressionEngine),
    }


def inspect_floor_profiles(profiles, entries, d):
    ribs = d.rib_centers
    pockets = entries[1:-1]
    for index, (entry, left, right) in enumerate(zip(pockets, ribs, ribs[1:]), 1):
        require("Placement.Base.x" in {key.lstrip(".") for key in entry["sketch_expressions"]},
                f"Floor field {index} lost its width-dependent position")
        near_values(entry["sketch_translation_mm"], [(left + right) / 2, 0, 0],
                    f"Floor field {index} sketch position")
        require(profiles[index].GeometryCount == 33 * 6,
                f"Floor field {index} must contain 33 six-sided apertures")
    for entry in (entries[0], entries[-1]):
        require(any("Sizing.PanelWidth" in expr for expr in entry["sketch_expressions"].values()),
                f"{entry['sketch']} lost its native panel width binding")
    rib_profile = profiles[-1]
    require(rib_profile.GeometryCount == 4 * len(ribs), "Floor must have five rib profiles")
    for index, center in enumerate(ribs):
        points = [rib_profile.Geometry[i].StartPoint for i in range(index * 4, index * 4 + 4)]
        near_values(
            [min(point.x for point in points), max(point.x for point in points),
             min(point.y for point in points), max(point.y for point in points)],
            [center - d.rib_width / 2, center + d.rib_width / 2, *d.rib_run],
            f"Floor rib {index + 1} profile",
        )
    near(entries[-1]["sketch_offset_mm"], d.grid_thickness, "Floor rib root plane")


def inspect_native(doc, d, rebuild=False):
    if rebuild:
        for obj in doc.Objects:
            if obj.TypeId in {"Sketcher::SketchObject", "PartDesign::Pad", "PartDesign::Pocket"}:
                obj.touch()
    doc.recompute()
    for obj in doc.Objects:
        healthy(obj)
    bodies = {obj.Name: obj for obj in doc.Objects if obj.TypeId == "PartDesign::Body"}
    require(set(bodies) == set(p.BODIES), f"Unexpected native bodies: {list(bodies)}")
    for group_name, members in (("Frames", p.FRAMES), ("Rails", p.RAILS), ("Floor", (p.FLOOR,))):
        group = doc.getObject(group_name)
        require(group and group.TypeId == "App::DocumentObjectGroup"
                and [body.Name for body in group.Group] == list(members),
                f"{group_name} membership differs from the assembly plan")
    require(all(obj.TypeId in {"App::VarSet", "App::DocumentObjectGroup",
                               "PartDesign::Body", "PartDesign::Plane", "PartDesign::Line",
                               "App::Origin", "App::Plane", "App::Line", "App::Point",
                               "PartDesign::Pad", "PartDesign::Pocket", "Sketcher::SketchObject"}
                for obj in doc.Objects),
            f"Unexpected native objects: {[(obj.Name, obj.TypeId) for obj in doc.Objects]}")
    sizing = doc.getObject("Sizing")
    require(sizing and sizing.TypeId == "App::VarSet", "Missing editable sizing parameters")
    sizing_mm = {}
    for name, target in (("ShoeWidth", d.shoe), ("ClearWidth", d.clear),
                         ("OverallWidth", d.width), ("SideThickness", d.side),
                         ("PanelWidth", d.panel_width)):
        property_value = getattr(sizing, name)
        sizing_mm[name] = property_value if name == "ShoeWidth" else property_value.Value
        near(sizing_mm[name], target, f"Sizing.{name}")
    sizing_expressions = dict(sizing.ExpressionEngine)
    require({"ClearWidth", "OverallWidth", "PanelWidth"} <= sizing_expressions.keys(),
            "Sizing lost the editable width expressions")

    evidence = {}
    shapes = {}
    for index, name in enumerate(p.BODIES):
        body = bodies[name]
        history = FRAME_HISTORY if name in p.FRAMES else RAIL_HISTORY if name in p.RAILS else FLOOR_HISTORY
        profiles = [obj for obj in body.Group if obj.TypeId == "Sketcher::SketchObject"]
        features = [obj for obj in body.Group if obj.TypeId in {"PartDesign::Pad", "PartDesign::Pocket"}]
        require(len(features) == len(history) == len(profiles) and body.Tip == features[-1],
                f"{name} lost native feature history")
        require(body.Visibility and features[-1].Visibility
                and all(not obj.Visibility for obj in [*features[:-1], *profiles]),
                f"{name} does not show only its final tip")
        entries = []
        for feature, sketch, (stem, kind) in zip(features, profiles, history):
            require(feature.Name.startswith(stem) and feature.TypeId == f"PartDesign::{kind}"
                    and sketch.Name.startswith(stem + "Profile") and feature.Profile[0] == sketch,
                    f"{name} lost its editable {stem} profile or feature")
            solid_shape(feature.Shape, feature.Name)
            entries.append(inspect_sketch(sketch, feature))
        if name in p.FRAMES:
            xlimits = (0, d.side) if index == 0 else (d.width - d.side, d.width)
            expected = [xlimits[0], 0, 0, xlimits[1], d.depth, d.pitch + d.key_z]
            lengths = [d.side, d.key_x, d.key_x + d.play, d.side, d.rebate]
        elif name in p.RAILS:
            y = d.seats[p.RAILS.index(name)]
            expected = [0, y - d.rail / 2, d.bottom, d.width, y + d.rail / 2, d.rail_top]
            lengths = [d.rail, d.rail - d.skin]
            require(all(entry["sketch_expressions"] for entry in entries),
                    f"{name} lost its sizing expressions")
        else:
            inset = d.side + d.grid_clearance
            expected = [inset, 0, d.rail_top - d.rib_height, d.width - inset, d.depth, d.sole]
            lengths = [d.grid_thickness] * (len(FLOOR_HISTORY) - 1) + [d.rib_height]
            inspect_floor_profiles(profiles, entries, d)
        near_values([entry["length_mm"] for entry in entries], lengths, f"{name} feature lengths")
        shape = body.Shape
        solid_shape(shape, name)
        measured = bounds(shape.BoundBox)
        near_values(measured, expected, f"{name} assembly bounds")
        base = body.Placement.Base
        evidence[name] = {
            "bounds_mm": measured,
            "volume_mm3": shape.Volume,
            "solid_count": len(shape.Solids),
            "translation_mm": [base.x, base.y, base.z],
            "rotation_quaternion": list(body.Placement.Rotation.Q),
            "expressions": dict(body.ExpressionEngine),
            "history": entries,
        }
        shapes[name] = shape

    intersections = {}
    for (name, shape), (other, second) in combinations(shapes.items(), 2):
        volume = shape.common(second).Volume
        require(isfinite(volume) and volume <= p.INTERFERENCE,
                f"{name} intersects {other} by {volume} mm³")
        intersections[f"{name}/{other}"] = volume
    return {
        "sizing_mm": sizing_mm,
        "sizing_expressions": sizing_expressions,
        "bodies": evidence,
        "intersections_mm3": intersections,
    }


def compare_native(a, b, description):
    require(a["sizing_expressions"] == b["sizing_expressions"],
            f"{description} changed the sizing expressions")
    for key, value in a["sizing_mm"].items():
        near(b["sizing_mm"][key], value, f"{description} {key}")
    require(list(a["bodies"]) == list(b["bodies"]), f"{description} changed body names")
    for name in a["bodies"]:
        left, right = a["bodies"][name], b["bodies"][name]
        for key in ("solid_count", "expressions"):
            require(left[key] == right[key], f"{description} changed {name} {key}")
        for key in ("bounds_mm", "translation_mm", "rotation_quaternion"):
            near_values(right[key], left[key], f"{description} {name} {key}")
        require(isclose(right["volume_mm3"], left["volume_mm3"], rel_tol=p.VOLUME_REL),
                f"{description} changed {name} volume")
        require(len(left["history"]) == len(right["history"]),
                f"{description} changed {name} history length")
        for before, after in zip(left["history"], right["history"]):
            context = f"{description} {name}/{before['feature']}"
            for key in ("feature", "type", "sketch", "constraints", "sketch_expressions"):
                require(before[key] == after[key], f"{context} changed {key}")
            for key in ("length_mm", "sketch_offset_mm"):
                near(after[key], before[key], f"{context} {key}")
            near_values(after["sketch_translation_mm"], before["sketch_translation_mm"],
                        f"{context} sketch position")
            require(before["dimensions_mm"].keys() == after["dimensions_mm"].keys(),
                    f"{context} changed named dimensions")
            for key, value in before["dimensions_mm"].items():
                near(after["dimensions_mm"][key], value, f"{context} {key}")


def nonempty(path):
    require(path.is_file() and path.stat().st_size > 0, f"Missing or empty export {path}")


def inspect_exports(doc, d, path):
    path.mkdir()
    stls = {}
    bodies = [doc.getObject(name) for name in p.BODIES]
    for body in bodies:
        shape = print_shape(body.Shape, body.Name, d)
        expected = bounds(shape.BoundBox)
        size = [maximum - minimum for minimum, maximum in zip(expected[:3], expected[3:])]
        if body.Name in p.FRAMES:
            target = [d.pitch + d.key_z, d.depth, d.side]
        elif body.Name in p.RAILS:
            span = (d.width + d.rail) / sqrt(2)
            target = [span, span, d.rail]
        else:
            target = [d.panel_width, d.depth, d.grid_thickness + d.rib_height]
        near_values(size, target, f"{body.Name} CAD print extents")
        require(all(0 < axis <= p.BED for axis in size),
                f"{body.Name} exceeds the P2S nominal build volume: {size}")
        near_values([(expected[i] + expected[i + 3]) / 2 for i in range(2)],
                    [p.BED / 2] * 2, f"{body.Name} print center")
        near(expected[2], 0, f"{body.Name} print bed plane")
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05,
                                      AngularDeflection=0.1, Relative=False)
        out = path / f"{body.Name}.stl"
        mesh.write(str(out))
        nonempty(out)
        reopened = Mesh.Mesh(str(out))
        require(reopened.isSolid() and not reopened.hasNonManifolds()
                and not reopened.hasSelfIntersections()
                and isfinite(reopened.Volume) and reopened.Volume > 0,
                f"{out.name} must be a closed, positive, manifold mesh without self-intersections")
        measured = bounds(reopened.BoundBox)
        near_values(measured, expected, f"{out.name} print bounds", p.MESH_TOL)
        require(all(0 < maximum - minimum <= p.BED
                    for minimum, maximum in zip(measured[:3], measured[3:])),
                f"{out.name} exceeds the P2S nominal build volume")
        require(isclose(reopened.Volume, shape.Volume, rel_tol=p.VOLUME_REL),
                f"{out.name} mesh volume does not match {body.Name}")
        stls[body.Name] = {"bounds_mm": measured, "volume_mm3": reopened.Volume,
                          "facets": reopened.CountFacets, "closed_manifold": True}
    out = path / "modular_shoe_rack.step"
    Part.export(bodies, str(out))
    nonempty(out)
    solids = list(Part.read(str(out)).Solids)
    require(len(solids) == len(bodies), f"STEP must contain {len(bodies)} assembly solids")
    step = {}
    for body in bodies:
        expected = bounds(body.Shape.BoundBox)
        matches = [solid for solid in solids if all(
            abs(a - b) <= p.LENGTH_TOL for a, b in zip(bounds(solid.BoundBox), expected)
        )]
        require(len(matches) == 1, f"STEP bounds do not uniquely identify {body.Name}")
        solid = matches[0]
        solid_shape(solid, f"STEP {body.Name}")
        require(isclose(solid.Volume, body.Shape.Volume, rel_tol=p.VOLUME_REL),
                f"STEP volume does not match {body.Name}")
        step[body.Name] = {"bounds_mm": bounds(solid.BoundBox), "volume_mm3": solid.Volume}
    return {"stl": stls, "step": step, "stl_coordinates": {
        "frame_left_y_degrees": 90, "frame_right_y_degrees": -90,
        "rails_x_degrees": 180, "rails_z_degrees_after_flip": 45,
        "floor_x_degrees": 180,
        "plate_center_mm": [p.BED / 2, p.BED / 2], "bottom_z_mm": 0,
    }}


def inspect_candidate(assembly, d, path, export):
    model = path / "models/modular_shoe_rack.FCStd"
    model.parent.mkdir(parents=True)
    doc = assembly(d)
    try:
        built = inspect_native(doc, d)
        doc.saveAs(str(model))
    finally:
        App.closeDocument(doc.Name)
    nonempty(model)
    doc = App.openDocument(str(model))
    require(doc is not None, f"Could not reopen {model}")
    try:
        reopened = inspect_native(doc, d, rebuild=True)
        compare_native(built, reopened, "Save and reopen")
        reopened.update(parameters=asdict(d), persistence_verified=True)
        if export:
            reopened["exports"] = inspect_exports(doc, d, path / "exports")
        return reopened
    finally:
        App.closeDocument(doc.Name)


def compare_width(case, reference, width_delta, label):
    for parameter in ("ClearWidth", "OverallWidth", "PanelWidth"):
        near(case["sizing_mm"][parameter] - reference["sizing_mm"][parameter],
             width_delta, f"{label} {parameter} change")
    for name in p.BODIES:
        left, right = reference["bodies"][name], case["bodies"][name]
        for key in ("solid_count", "expressions"):
            require(left[key] == right[key], f"{label} changed {name} {key}")
        near_values(right["rotation_quaternion"], left["rotation_quaternion"], name)
        expected = list(left["bounds_mm"])
        if name == p.FRAMES[1]:
            expected[0] += width_delta
        if name != p.FRAMES[0]:
            expected[3] += width_delta
        near_values(right["bounds_mm"], expected, f"{label} {name} bounds")
        require(len(left["history"]) == len(right["history"]),
                f"{label} changed {name} history length")
        for before, after in zip(left["history"], right["history"]):
            context = f"{label} {name}/{before['feature']}"
            for key in ("feature", "type", "sketch", "constraints", "sketch_expressions"):
                require(before[key] == after[key], f"{context} changed {key}")
            for key in ("length_mm", "sketch_offset_mm"):
                near(after[key], before[key], f"{context} {key}")
            require(before["dimensions_mm"].keys() == after["dimensions_mm"].keys(),
                    f"{context} changed dimension names")
            driven = {path.lstrip(".") for path in before["sketch_expressions"]}
            for key, value in before["dimensions_mm"].items():
                if f"Constraints.{key}" not in driven:
                    near(after["dimensions_mm"][key], value, f"{context}/{key}")
                elif name in p.RAILS:
                    near(after["dimensions_mm"][key], value + width_delta, f"{context}/{key}")


def compare(results, baseline_model):
    baseline = results["baseline"]
    compare_native(baseline, results["repeat"], "Independent baseline repeat")
    reference = results.get("reference", baseline)
    widths = {}
    for case, width, clear, outside, panel in (
        (results["narrow"], 100, 210, 226, 209),
        (reference, 105, 220, 236, 219),
        (results["wide"], 110, 230, 246, 229),
    ):
        names = ("ShoeWidth", "ClearWidth", "OverallWidth", "PanelWidth")
        actual = [case["sizing_mm"][name] for name in names]
        near_values(actual, [width, clear, outside, panel], f"W{width} sizing table")
        compare_width(case, reference, outside - 236, f"W{width}")
        widths[str(width)] = dict(zip(names, actual))

    doc = App.openDocument(str(baseline_model))
    require(doc is not None, f"Could not reopen {baseline_model} for native resizing")
    resized = []
    native_bounds = []
    try:
        sizing = doc.getObject("Sizing")
        require(sizing.getTypeIdOfProperty("ShoeWidth") == "App::PropertyFloatConstraint",
                "Native shoe width is missing input limits")
        for attempt, bound in ((p.SHOE_MIN - 1, p.SHOE_MIN), (p.SHOE_MAX + 1, p.SHOE_MAX)):
            sizing.ShoeWidth = attempt
            near(sizing.ShoeWidth, bound, "Native width input boundary")
            native_bounds.append(sizing.ShoeWidth)
        for key in ("narrow", "wide", "baseline"):
            case = results[key]
            d = p.Dimensions(**case["parameters"])
            sizing.ShoeWidth = d.shoe
            actual = inspect_native(doc, d)
            compare_native(case, actual, f"Reopened sizing at W{d.shoe:g}")
            resized.append(d.shoe)
    finally:
        App.closeDocument(doc.Name)
    results["comparison"] = {
        "repeat_matches_baseline": True,
        "width_table_mm": widths,
        "unsaved_native_width_sequence_mm": resized,
        "native_width_input_bounds_mm": native_bounds,
        "native_width_variations_match_regenerated_cases": True,
    }



# Straight assembly motions have rectilinear envelopes. Test the complete
# travel (identical for removal), including the adjoining level where present.
def moved(shape, x=0, y=0, z=0):
    copy = shape.copy()
    copy.translate(App.Vector(x, y, z))
    return copy


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, App.Vector(x, y, z))


def clear_of(a, b, label):
    first, second = a.BoundBox, b.BoundBox
    # Coincident bearing planes have no positive-volume overlap.
    overlaps = (
        min(first.XMax, second.XMax) - max(first.XMin, second.XMin),
        min(first.YMax, second.YMax) - max(first.YMin, second.YMin),
        min(first.ZMax, second.ZMax) - max(first.ZMin, second.ZMin),
    )
    if min(overlaps) > 0 and a.common(b).Volume > p.INTERFERENCE:
        raise ValueError(f"Interference during {label}")


def measured(actual, expected, label):
    if abs(actual - expected) > 1e-5:
        raise ValueError(f"{label}: got {actual}, expected {expected}")
    return actual


def bearing(lower, upper, plane):
    def surfaces(shape):
        for face in shape.Faces:
            bounds = face.BoundBox
            if abs(bounds.ZMin - plane) < 1e-6 and abs(bounds.ZMax - plane) < 1e-6:
                yield face

    return [patch for a in surfaces(lower) for b in surfaces(upper)
            for patch in a.common(b).Faces]


def joints(d, frames, rails):
    travel = d.entry - d.bottom
    seats = []
    for y, rail_shape in zip(d.seats, rails):
        for index, frame_shape in enumerate(frames):
            def local_box(u, breadth, z, length, height):
                x = u if index == 0 else d.width - u - length
                return box(x, y - breadth / 2, z, length, breadth, height)

            # Move both frames inward over both heads at entry height.
            # At no point does the wider central span enter either frame.
            slide = local_box(0, d.rail, d.entry, d.side, d.rail)
            clear_of(slide, frame_shape, "lateral insertion")
            for u, length, width in ((0, d.head, d.rail),
                                     (d.head, d.inset - d.head, d.neck)):
                plug = local_box(u, width, d.bottom, length, d.rail)
                measured(plug.common(rail_shape).Volume, plug.Volume, "solid joint")
                clear_of(local_box(u, width, d.bottom, length, d.rail + travel),
                         frame_shape, "simultaneous drop")
            # Verify actual openings with clearance gauges and intact stops
            # on both flanks of the throat. No reliance on friction.
            for u, length, width, z, height in (
                (0, d.side, d.rail, d.bottom + d.drop, d.rail + 2 * d.play),
                (0, d.rebate, d.rail, d.bottom, d.drop),
                (d.rebate, d.side - d.rebate, d.neck, d.bottom, d.drop),
            ):
                clear_of(local_box(u, width + 2*d.play, z, length, height),
                         frame_shape, "sliding clearance")
            stop = local_box(d.rebate, d.rail, d.bottom, d.side - d.rebate, d.drop)
            measured(stop.common(frame_shape).Volume,
                     2 * d.overlap * (d.side - d.rebate) * d.drop, "retaining shoulders")
            patches = bearing(frame_shape, rail_shape, d.bottom)
            area = sum(face.Area for face in patches)
            seats.append(measured(area, d.head*d.rail + (d.side-d.head)*d.neck, "rail seat"))
    return dict(seat_mm2=seats, lift_mm=travel, drop_mm=d.drop, overlap_mm=d.overlap,
                play_mm=d.play, throat_wall_mm=d.foot - d.front - d.rail/2 - d.play,
                top_wall_mm=d.seat_top - d.entry - d.rail - d.play,
                retaining_stock_mm=d.side - d.rebate)


def hull(points):
    points = sorted(set((round(v.Point.x, 7), round(v.Point.y, 7)) for v in points))

    def half(seq):
        chain = []
        for x, y in seq:
            while len(chain) >= 2:
                (a, b), (c, e) = chain[-2:]
                if (c-a)*(y-b) - (e-b)*(x-a) > 1e-7:
                    break
                chain.pop()
            chain.append((x, y))
        return chain

    return half(points)[:-1] + half(reversed(points))[:-1]


def margin(polygon, x, y):
    from math import hypot
    result = min(((c-a)*(y-b) - (e-b)*(x-a)) / hypot(c-a, e-b)
                 for (a, b), (c, e) in zip(polygon, polygon[1:] + polygon[:1]))
    if result <= 0:
        raise ValueError("Mass projection outside its contact polygon")
    return result


def stacking(d, shapes):
    floor = box(0, 0, -1, d.width, d.depth, 1)
    contacts = []
    measured_tip_gaps = []
    stack_key_tips = []
    for i, frame_shape in enumerate(shapes[:len(p.FRAMES)]):
        above = moved(frame_shape, z=d.pitch)
        clear_of(above, frame_shape, "stacking")
        # From initial contact to seating the full bounding prism of each
        # key must fit through the open socket. Above that the levels separate.
        u = d.side - d.key_x if i == 0 else d.width - d.side
        for y in d.keys:
            prism = box(u, y-d.key_y/2, d.pitch, d.key_x, d.key_y, d.key_z)
            key = frame_shape.common(prism)
            measured(key.Volume, d.key_x * (d.key_y*d.key_z - d.lead**2), "chamfered key")
            measured(key.BoundBox.ZMax, d.pitch + d.key_z, "key tip elevation")
            gauge = box(u-d.play if i == 0 else u, y-d.key_y/2-d.play, 0,
                        d.key_x + d.play, d.key_y+2*d.play, d.socket)
            clear_of(gauge, frame_shape, "socket insertion")
            wall = box(0 if i == 0 else d.width - d.side, y-d.key_y/2-d.play, 0,
                       d.side, d.key_y+2*d.play, d.socket)
            measured(wall.common(frame_shape).Volume, wall.Volume - gauge.Volume, "socket wall")
            # A witness strictly inside the socket finds the actual roof.
            witness = box(u + d.key_x/4, y - d.key_y/4, 0,
                          d.key_x/2, d.key_y/2, d.bottom)
            ceiling = frame_shape.common(witness).BoundBox.ZMin
            measured(ceiling, d.socket, "socket roof")
            tip_height = key.BoundBox.ZMax - d.pitch
            measured_tip_gaps.append(measured(ceiling - tip_height,
                                              d.socket - d.key_z, "tip gap"))
            stack_key_tips.append(tip_height)
        contacts += bearing(floor, frame_shape, 0)

    area = d.foot*d.side - (d.key_x+d.play)*(d.key_y+2*d.play)
    def support(faces, z):
        require(len(faces) == 4, "Missing floor or shoulder contacts")
        areas = [measured(face.Area, area, "support land") for face in faces]
        polygon = hull(vertex for face in faces for vertex in face.Vertexes)
        return dict(z_mm=z, areas_mm2=areas, polygon_mm=polygon)

    supports = [support(contacts, 0)]
    levels = [[moved(shape, z=i*d.pitch) for shape in shapes] for i in range(p.MAX_LEVELS)]
    frame_count = len(p.FRAMES)
    for i, level in enumerate(levels):
        measured(level[p.BODIES.index(p.FLOOR)].BoundBox.ZMax, d.sole+i*d.pitch, "sole pitch")
        for previous in levels[:i]:
            for lower in previous:
                for upper in level:
                    clear_of(lower, upper, "level repetition")
        if i:
            plane = i * d.pitch
            previous = levels[i - 1]
            patches = [face for lower, upper in zip(previous[:frame_count], level[:frame_count])
                       for face in bearing(lower, upper, plane)]
            supports.append(support(patches, plane))
            # For an upward approach or release, only the previous frame keys
            # can overlap the moving level's Z interval. The open sockets and
            # full-profile key gauges above prove clearance while they overlap.
            require(all(shape.BoundBox.ZMax < plane for shape in previous[frame_count:])
                    and all(shape.BoundBox.ZMin > plane + max(stack_key_tips)
                            for shape in level[frame_count:]),
                    "Non-frame bodies enter the vertical stacking sweep")
            supports[-1].update(
                tip_gaps_mm=measured_tip_gaps,
                key_overlap_travel_mm=max(stack_key_tips),
                vertical_approach_and_release_verified=True,
            )

    masses = [(s.Volume*p.DENSITY/1000, s.Solids[0].CenterOfMass.x, s.Solids[0].CenterOfMass.y) for s in shapes]
    rack_mass = sum(m for m, _, _ in masses)
    left = d.side + d.margin + d.shoe/2
    right = d.width - left
    margins = {}
    for footwear, _, _, _ in d.footwear:
        margins[footwear] = {}
        for count in range(1, p.MAX_LEVELS + 1):
            for base in range(count):
                # Levels above the interface contribute to the moment. Both
                # reference types use the same lane centers and item mass.
                n = count - base
                scenarios = {
                    "empty": [], "paired": [left, right] * n, "left": [left] * n,
                    "right": [right] * n, "top_left": [left], "top_right": [right],
                    "top_pair": [left, right],
                }
                row = {}
                for case, xs in scenarios.items():
                    loads = masses * n + [(p.SHOE_GRAMS, x, d.depth / 2) for x in xs]
                    total = sum(m for m, _, _ in loads)
                    x = sum(m * x for m, x, _ in loads) / total
                    y = sum(m * y for m, _, y in loads) / total
                    row[case] = margin(supports[base]["polygon_mm"], x, y)
                margins[footwear][f"{count} levels at Z{base * d.pitch}"] = row
    return dict(contact_each_mm2=area, supports=supports, rack_g=rack_mass,
                tip_gaps_mm=measured_tip_gaps, signed_margins_mm=margins)


def plate(shape, name, d):
    posed = print_shape(shape, name, d)
    bounds = posed.BoundBox
    extents = [bounds.XLength, bounds.YLength, bounds.ZLength]
    measured(bounds.ZMin, 0, "bed plane")
    if max(extents) > p.BED or min(bounds.XMin, bounds.YMin) < 0 or max(bounds.XMax, bounds.YMax) > p.BED:
        raise ValueError(f"{name} exceeds nominal bed")
    starts = [f for f in posed.Faces if f.BoundBox.ZMax < 1e-6]
    if len(starts) != 1:
        raise ValueError(f"Expected one connected bed island for {name}")
    island = starts[0]
    polygon = hull(island.Vertexes)
    if name in p.FRAMES:
        expected = [d.pitch + d.key_z, d.depth, d.side]
        sections = dict(post=d.post, diagonal=d.web, key=d.key_y, rebate_depth=d.rebate)
        neck = d.web
    elif name in p.RAILS:
        diagonal = (d.width + d.rail) / 2**0.5
        expected = [diagonal, diagonal, d.rail]
        sections = dict(strip=d.rail, skin=d.skin, rib=d.web, head=d.head)
        neck = d.neck
    else:
        expected = [d.panel_width, d.depth, d.grid_thickness + d.rib_height]
        sections = dict(web=d.web, border_min=d.grid_border, bearing_band=d.bearing_depth,
                        root=d.rib_width, rib_height=d.rib_height, cell_flats=d.hex_flats)
        neck = d.web
    near_values(extents, expected, f"{name} plate extent")
    # These are prismatic sections. Between successive vertex planes both
    # volume and XY first moments vary linearly, so the projected center
    # stays on the segment between endpoint projections.
    breaks = {round(v.Point.z, 7) for v in posed.Vertexes}
    heights = {p.LAYER, 2*p.LAYER} | {h for h in breaks if h > 0}
    if name == p.FLOOR:
        heights.update(d.grid_thickness + layer*p.LAYER for layer in (1, 2))
    growth = []
    previous_z = previous_volume = 0.0
    for z in sorted(heights):
        part = posed.common(box(0, 0, 0, p.BED, p.BED, z))
        if len(part.Solids) != 1:
            raise ValueError(f"Floating section in {name} up to {z}")
        x, y = part.Solids[0].CenterOfMass.x, part.Solids[0].CenterOfMass.y
        growth.append(dict(z=z, xy=[x, y], margin_mm=margin(polygon, x, y),
                           accumulated_mm3=part.Volume,
                           interval_mean_area_mm2=(part.Volume-previous_volume)/(z-previous_z)))
        previous_z, previous_volume = z, part.Volume
        if z == p.LAYER:
            measured(part.Volume, island.Area*z, "continuous first layer")
    # Retain exact planar loops separately from the convex support polygon.
    def outline(wire):
        return [[v.Point.x, v.Point.y] for v in wire.OrderedVertexes]

    contours = dict(outer=outline(island.OuterWire),
                    openings=[outline(w) for w in island.Wires if not w.isSame(island.OuterWire)])
    return dict(extents_mm=extents, footprint_mm2=island.Area, polygon_mm=polygon,
                footprint_loops_mm=contours, sections_mm=sections,
                centered_edge_margins_mm=[(p.BED - extent) / 2 for extent in extents[:2]],
                connected_from_mm=0, neck_mm=neck, growth=growth,
                socket_bridge_mm=d.key_y+2*d.play if name in p.FRAMES else 0)


def manufacturing(stage, results):
    from components import rail
    from floor_checks import inspect_floor

    report = {}
    for key in ("baseline", "narrow", "wide", "alternate", "reference"):
        if key not in results:
            continue
        d = p.Dimensions(**results[key]["parameters"])
        doc = App.openDocument(str(stage / key / "models/modular_shoe_rack.FCStd"))
        try:
            doc.recompute()
            shapes = {name: doc.getObject(name).Shape.copy() for name in p.BODIES}
            for first, second in combinations(shapes.values(), 2):
                clear_of(first, second, "assembly")
            assembly_bounds = (
                [min(getattr(shape.BoundBox, coordinate) for shape in shapes.values())
                 for coordinate in ("XMin", "YMin", "ZMin")]
                + [max(getattr(shape.BoundBox, coordinate) for shape in shapes.values())
                   for coordinate in ("XMax", "YMax", "ZMax")]
            )
            near_values(assembly_bounds, [0, 0, 0, d.width, d.depth, d.pitch + d.key_z],
                        "whole level nominal bounds")
            require(max(assembly_bounds[3:5]) <= p.BED, "Whole rack exceeds footprint")

            volumes = {name: shape.Volume / 1000 for name, shape in shapes.items()}
            pair = sum(volumes[name] for name in p.RAILS)
            require(pair < p.DECK_CM3, "Both rails must use less than the comparison deck")
            section = rail.section(d)
            expected_rail = (section["area_mm2"] * (d.width - 2 * d.inset)
                             + 2 * d.rail * (d.head * d.rail + (d.inset - d.head) * d.neck))
            for name in p.RAILS:
                measured(shapes[name].Volume, expected_rail, "rail volume")
            sheet = d.panel_width * d.depth * d.grid_thickness / 1000
            panel = volumes[p.FLOOR]
            report[key] = dict(
                assembly_bounds_mm=assembly_bounds, web_mm=d.web,
                volumes_cm3=volumes, total_cm3=sum(volumes.values()), rails_cm3=pair,
                rail_saving_percent=100 * (1 - pair / p.DECK_CM3), midspan=section,
                panel_cm3=panel, solid_sheet_cm3=sheet, grid_plus_rails_cm3=panel + pair,
                panel_saving_percent=100 * (1 - panel / sheet), nominal_nozzle_mm=0.4,
                joints=joints(d, [shapes[name] for name in p.FRAMES],
                             [shapes[name] for name in p.RAILS]),
                floor=inspect_floor(d, list(shapes.values())),
                stack=stacking(d, list(shapes.values())),
                plates={name: plate(shape, name, d) for name, shape in shapes.items()},
            )
        finally:
            App.closeDocument(doc.Name)
    comparison = [report["baseline"], report["alternate"]]
    selected = min(comparison, key=lambda case: (case["total_cm3"], -case["midspan"]["inertia_mm4"]))
    require(selected is report["baseline"],
            f"Set SELECTED_WEB to {selected['web_mm']:g} mm and rerun the selected baseline")
    report["material_selection"] = {
        "selected_web_mm": selected["web_mm"],
        "basis": "Lowest complete feasible CAD volume, then highest rail section second moment",
    }
    return report
