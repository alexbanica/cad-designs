"""Inspect native shoe-rack candidates and exports in the FreeCAD console."""
from dataclasses import asdict
from itertools import combinations
from math import isclose, isfinite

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
    if name in p.BODIES[:2]:
        angle = 90 if name == "FrameLeft" else -90
        oriented.rotate(zero, App.Vector(0, 1, 0), angle)
    else:
        require(name in p.BODIES[2:], f"Unknown printable body {name}")
        oriented.rotate(zero, App.Vector(1, 0, 0), 180)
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
    return {
        "feature": feature.Name,
        "type": feature.TypeId,
        "sketch": sketch.Name,
        "constraints": constraints,
        "dimensions_mm": dimensions,
        "length_mm": feature.Length.Value,
        "sketch_offset_mm": sketch.Placement.Base.z,
        "sketch_expressions": dict(sketch.ExpressionEngine),
    }


def inspect_native(doc, d):
    for obj in doc.Objects:
        obj.touch()
    doc.recompute()
    for obj in doc.Objects:
        healthy(obj)
    bodies = {obj.Name: obj for obj in doc.Objects if obj.TypeId == "PartDesign::Body"}
    require(set(bodies) == set(p.BODIES), f"Unexpected native bodies: {list(bodies)}")
    for group_name, members in (("Frames", p.BODIES[:2]), ("Rails", p.BODIES[2:])):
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
                         ("OverallWidth", d.width), ("SideThickness", d.side)):
        sizing_mm[name] = getattr(sizing, name).Value
        near(sizing_mm[name], target, f"Sizing.{name}")
    sizing_expressions = dict(sizing.ExpressionEngine)
    require({"ClearWidth", "OverallWidth"} <= sizing_expressions.keys(),
            "Sizing lost the editable width expressions")

    evidence = {}
    shapes = {}
    for index, name in enumerate(p.BODIES):
        body = bodies[name]
        history = FRAME_HISTORY if index < 2 else RAIL_HISTORY
        profiles = [obj for obj in body.Group if obj.TypeId == "Sketcher::SketchObject"]
        features = [obj for obj in body.Group if obj.TypeId in {"PartDesign::Pad", "PartDesign::Pocket"}]
        require(len(features) == len(history) == len(profiles) and body.Tip == features[-1],
                f"{name} lost native feature history")
        entries = []
        for feature, sketch, (stem, kind) in zip(features, profiles, history):
            require(feature.Name.startswith(stem) and feature.TypeId == f"PartDesign::{kind}"
                    and sketch.Name.startswith(stem + "Profile") and feature.Profile[0] == sketch,
                    f"{name} lost its editable {stem} profile or feature")
            solid_shape(feature.Shape, feature.Name)
            entries.append(inspect_sketch(sketch, feature))
        if index < 2:
            xlimits = (0, d.side) if index == 0 else (d.width - d.side, d.width)
            expected = [xlimits[0], 0, 0, xlimits[1], d.depth, d.pitch + d.key_z]
            lengths = [d.side, d.key_x, d.key_x + d.play, d.side, d.rebate]
        else:
            y = d.seats[index - 2]
            expected = [0, y - d.rail / 2, d.bottom, d.width, y + d.rail / 2, d.sole]
            lengths = [d.rail, d.rail - d.skin]
            require(all(entry["sketch_expressions"] for entry in entries),
                    f"{name} lost its sizing expressions")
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
        require(isclose(reopened.Volume, shape.Volume, rel_tol=p.VOLUME_REL),
                f"{out.name} mesh volume does not match {body.Name}")
        stls[body.Name] = {"bounds_mm": measured, "volume_mm3": reopened.Volume,
                          "facets": reopened.CountFacets, "closed_manifold": True}
    out = path / "modular_shoe_rack.step"
    Part.export(bodies, str(out))
    nonempty(out)
    solids = list(Part.read(str(out)).Solids)
    require(len(solids) == len(bodies), "STEP must contain four assembly solids")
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
        reopened = inspect_native(doc, d)
        compare_native(built, reopened, "Save and reopen")
        reopened.update(parameters=asdict(d), persistence_verified=True)
        if export:
            reopened["exports"] = inspect_exports(doc, d, path / "exports")
        return reopened
    finally:
        App.closeDocument(doc.Name)


def compare(results):
    baseline, narrow = results["baseline"], results["narrow"]
    compare_native(baseline, results["repeat"], "Independent baseline repeat")
    baseline = results.get("reference", baseline)
    near(baseline["sizing_mm"]["OverallWidth"] - narrow["sizing_mm"]["OverallWidth"], 10,
         "Width change at 110 mm")
    near(baseline["sizing_mm"]["ClearWidth"] - narrow["sizing_mm"]["ClearWidth"], 10,
         "Clear width change at 110 mm")
    for index, name in enumerate(p.BODIES):
        left, right = baseline["bodies"][name], narrow["bodies"][name]
        for key in ("solid_count", "expressions"):
            require(left[key] == right[key], f"Narrow case changed {name} {key}")
        near_values(right["rotation_quaternion"], left["rotation_quaternion"], name)
        expected = list(left["bounds_mm"])
        if index == 1:
            expected[0] -= 10
        if index > 0:
            expected[3] -= 10
        near_values(right["bounds_mm"], expected, f"Narrow {name} bounds")
        require(len(left["history"]) == len(right["history"]),
                f"Narrow case changed {name} history length")
        for before, after in zip(left["history"], right["history"]):
            for key in ("feature", "type", "sketch", "constraints", "sketch_expressions"):
                require(before[key] == after[key], f"Narrow case changed {name} {key}")
            for key in ("length_mm", "sketch_offset_mm"):
                near(after[key], before[key], f"Narrow {name} {key}")
            require(before["dimensions_mm"].keys() == after["dimensions_mm"].keys(),
                    f"Narrow case changed {name} dimension names")
            driven = {path.lstrip(".") for path in before["sketch_expressions"]}
            for key, value in before["dimensions_mm"].items():
                change = 10 if f"Constraints.{key}" in driven else 0
                near(after["dimensions_mm"][key], value - change, f"Narrow {name}/{key}")
    results["comparison"] = {
        "repeat_matches_baseline": True,
        "narrow_shoe_width_mm": narrow["sizing_mm"]["ShoeWidth"],
        "narrow_rail_span_reduction_mm": 10,
        "frame_profile_and_seat_dimensions_preserved": True,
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
    if a.BoundBox.intersect(b.BoundBox) and a.common(b).Volume > p.INTERFERENCE:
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
                top_wall_mm=d.seat_top - d.entry - d.rail - d.play)


def shoes(d, shapes):
    start = (d.depth - d.length) / 2
    xs = [d.side + d.margin, d.side + d.margin + d.shoe + d.gap]
    pair = [box(x, start, d.sole, d.shoe, d.length, d.height) for x in xs]
    # The swept interval begins with the entire shoe forward of Y=0.
    sweeps = [box(x, -d.length, d.sole, d.shoe, d.length * 2 + start, d.height) for x in xs]
    contacts = []
    for i, sweep in enumerate(sweeps):
        clear_of(sweep, pair[1-i], "single shoe with neighbor")
        for shape in shapes:
            clear_of(sweep, shape, "shoe insertion")
            clear_of(sweep, moved(shape, z=d.pitch), "shoe below next level")
        for support in shapes[2:]:
            faces = bearing(support, pair[i], d.sole)
            area = measured(sum(face.Area for face in faces), d.shoe*d.rail, "sole contact")
            contacts.append(area)
    # Both trajectories stay disjoint even if begun at different times.
    clear_of(*sweeps, "paired insertion")
    return dict(sole_contacts_mm2=contacts, y_sweep_mm=[-d.length, start+d.length],
                overhang_mm=-start, upper_clearance_mm=d.pitch - d.rail - d.height,
                paths=["single left", "single right", "paired", "reverse of each"])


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
    shoulders = []
    for i, frame_shape in enumerate(shapes[:2]):
        above = moved(frame_shape, z=d.pitch)
        clear_of(above, frame_shape, "stacking")
        # From initial contact to seating the full bounding prism of each
        # key must fit through the open socket. Above that the levels separate.
        u = d.side - d.key_x if i == 0 else d.width - d.side
        for y in d.keys:
            prism = box(u, y-d.key_y/2, d.pitch, d.key_x, d.key_y, d.key_z)
            measured(frame_shape.common(prism).Volume,
                     d.key_x * (d.key_y*d.key_z - d.lead**2), "chamfered key")
            gauge = box(u-d.play if i == 0 else u, y-d.key_y/2-d.play, 0,
                        d.key_x + d.play, d.key_y+2*d.play, d.socket)
            clear_of(gauge, frame_shape, "socket insertion")
            wall = box(0 if i == 0 else d.width - d.side, y-d.key_y/2-d.play, 0,
                       d.side, d.key_y+2*d.play, d.socket)
            measured(wall.common(frame_shape).Volume, wall.Volume - gauge.Volume, "socket wall")
        contacts += bearing(floor, frame_shape, 0)
        shoulders += bearing(frame_shape, above, d.pitch)

    area = d.foot*d.side - (d.key_x+d.play)*(d.key_y+2*d.play)
    for faces in (contacts, shoulders):
        if len(faces) != 4:
            raise ValueError("Missing floor or shoulder contacts")
        for face in faces:
            measured(face.Area, area, "support land")
    polygons = [hull(v for f in faces for v in f.Vertexes) for faces in (contacts, shoulders)]
    levels = [[moved(shape, z=i*d.pitch) for shape in shapes] for i in range(p.MAX_LEVELS)]
    for i, level in enumerate(levels):
        measured(level[2].BoundBox.ZMax, d.sole+i*d.pitch, "sole pitch")
        for previous in levels[:i]:
            for lower in previous:
                for upper in level:
                    clear_of(lower, upper, "level repetition")

    masses = [(s.Volume*p.DENSITY/1000, s.Solids[0].CenterOfMass.x, s.Solids[0].CenterOfMass.y) for s in shapes]
    rack_mass = sum(m for m, _, _ in masses)
    left = d.side + d.margin + d.shoe/2
    right = d.width - left
    margins = {}
    for count in range(1, p.MAX_LEVELS+1):
        for base in range(count):
            # Only the levels resting on this interface contribute to its moment.
            n = count - base
            scenarios = {"empty": [], "paired": [left, right]*n, "left": [left]*n,
                         "right": [right]*n, "top_left": [left], "top_right": [right],
                         "top_pair": [left, right]}
            row = {}
            for case, xs in scenarios.items():
                loads = masses*n + [(p.SHOE_GRAMS, x, d.depth/2) for x in xs]
                total = sum(m for m, _, _ in loads)
                x = sum(m*x for m, x, _ in loads)/total
                y = sum(m*y for m, _, y in loads)/total
                row[case] = margin(polygons[int(base > 0)], x, y)
            margins[f"{count} levels at Z{base*d.pitch}"] = row
    return dict(contact_each_mm2=area, polygons_mm=polygons, rack_g=rack_mass,
                tip_gap_mm=d.socket-d.key_z, signed_margins_mm=margins)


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
    is_frame = name.startswith("Frame")
    expected = ([d.side, d.depth, d.pitch+d.key_z] if is_frame
                else [d.rail, (d.width + d.rail)/2**0.5, (d.width + d.rail)/2**0.5])
    for actual, target in zip(sorted(extents), sorted(expected)):
        measured(actual, target, "plate extent")
    measured(extents[2], d.side if is_frame else d.rail, "print height")
    # These are prismatic sections. Between successive vertex planes both
    # volume and XY first moments vary linearly, so the projected center
    # stays on the segment between endpoint projections.
    breaks = {round(v.Point.z, 7) for v in posed.Vertexes}
    heights = sorted({p.LAYER, 2*p.LAYER} | {h for h in breaks if h > 0})
    growth = []
    for z in heights:
        part = posed.common(box(0, 0, 0, p.BED, p.BED, z))
        if len(part.Solids) != 1:
            raise ValueError(f"Floating section in {name} up to {z}")
        x, y = part.Solids[0].CenterOfMass.x, part.Solids[0].CenterOfMass.y
        growth.append(dict(z=z, xy=[x, y], margin_mm=margin(polygon, x, y)))
        if z == p.LAYER:
            measured(part.Volume, island.Area*z, "continuous first layer")
    # Retain exact planar loops separately from the convex support polygon.
    def outline(wire):
        return [[v.Point.x, v.Point.y] for v in wire.OrderedVertexes]

    contours = dict(outer=outline(island.OuterWire),
                    openings=[outline(w) for w in island.Wires if not w.isSame(island.OuterWire)])
    sections = (dict(post=d.post, diagonal=d.web, key=d.key_y, rebate_depth=d.rebate)
                if is_frame else dict(strip=d.rail, skin=d.skin, rib=d.web, head=d.head))
    return dict(extents_mm=extents, footprint_mm2=island.Area, polygon_mm=polygon,
                footprint_loops_mm=contours, sections_mm=sections,
                connected_from_mm=0, neck_mm=d.web if is_frame else d.neck,
                growth=growth, socket_bridge_mm=d.key_y+2*d.play if is_frame else 0)


def manufacturing(stage, results):
    from components import rail
    report = {}
    for key in ("baseline", "narrow", "heavy"):
        d = p.Dimensions(**results[key]["parameters"])
        doc = App.openDocument(str(stage / key / "models/modular_shoe_rack.FCStd"))
        try:
            doc.recompute()
            shapes = [doc.getObject(name).Shape.copy() for name in p.BODIES]
            for a, b in combinations(shapes, 2):
                clear_of(a, b, "assembly")
            volumes = {name: shape.Volume/1000 for name, shape in zip(p.BODIES, shapes)}
            pair = sum(volumes[name] for name in p.BODIES[2:])
            if pair >= p.DECK_CM3:
                raise ValueError("Both rails must use less than the comparison deck")
            section = rail.section(d)
            measured(shapes[2].Volume, section["area_mm2"]*(d.width - 2*d.inset)
                     + 2*d.rail*(d.head*d.rail + (d.inset-d.head)*d.neck), "rail volume")
            report[key] = dict(
                volumes_cm3=volumes, total_cm3=sum(volumes.values()), rails_cm3=pair,
                saving_percent=100*(1-pair/p.DECK_CM3), midspan=section,
                joints=joints(d, shapes[:2], shapes[2:]), shoes=shoes(d, shapes),
                stack=stacking(d, shapes),
                plates={n: plate(s, n, d) for n, s in zip(p.BODIES, shapes)},
            )
        finally:
            App.closeDocument(doc.Name)
    if report["baseline"]["total_cm3"] >= report["heavy"]["total_cm3"]:
        raise ValueError("Selected section no longer minimizes whole-level volume")
    return report
