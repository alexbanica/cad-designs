"""Inspect native stabilizer candidates, their exports and their print poses."""

from dataclasses import asdict, replace
from math import hypot, isclose, isfinite

import FreeCAD as App
import Mesh
import MeshPart
import Part

from stabilizers.parameters import BODY_GROUPS, WIDTH_MAX, WIDTH_MIN, WIDTH_REFERENCE

BODIES = tuple(name for group in BODY_GROUPS.values() for name in group)
FEATURES = {"PartDesign::Pad", "PartDesign::Pocket", "PartDesign::Fillet", "PartDesign::Chamfer"}
NATIVE_TYPES = FEATURES | {
    "App::VarSet", "App::DocumentObjectGroup", "PartDesign::Body",
    "App::Origin", "App::Plane", "App::Line", "App::Point", "PartDesign::Plane",
    "PartDesign::Line", "Sketcher::SketchObject",
}
STEM = "modular_shoe_rack_stabilizers"
MODEL = f"models/{STEM}.FCStd"
LENGTH_TOL = 0.01
MESH_TOL = 0.1
VOLUME_REL = 0.0001
INTERFERENCE = 0.001
BED = 256
EPS = 1e-7
LAYER = 0.2


def require(condition, message):
    if not condition:
        raise ValueError(message)


def near(value, expected, message, tolerance=LENGTH_TOL):
    require(isclose(value, expected, abs_tol=tolerance, rel_tol=0),
            f"{message}: expected {expected}, got {value}")


def near_values(values, expected, message, tolerance=LENGTH_TOL):
    for index, (value, target) in enumerate(zip(values, expected, strict=True)):
        near(value, target, f"{message} [{index}]", tolerance)


def vector(point):
    return [point.x, point.y, point.z]


def bounds(shape):
    box = shape.BoundBox
    return [box.XMin, box.YMin, box.ZMin, box.XMax, box.YMax, box.ZMax]


def shape_record(shape):
    return {"bounds_mm": bounds(shape), "volume_mm3": shape.Volume,
            "center_mm": vector(shape.Solids[0].CenterOfMass), "faces": len(shape.Faces)}


def require_solid(shape, label):
    require(not shape.isNull() and shape.isValid() and len(shape.Solids) == 1
            and isfinite(shape.Volume) and shape.Volume > 0,
            f"{label} must contain one valid positive solid")


def inspect_sketch(sketch):
    diagnostics = ("ConflictingConstraints", "RedundantConstraints",
                   "PartiallyRedundantConstraints", "MalformedConstraints")
    require(sketch.solve() == 0 and sketch.FullyConstrained and sketch.DoF == 0,
            f"{sketch.Name} does not solve with zero freedom")
    require(not any(getattr(sketch, item) for item in diagnostics),
            f"{sketch.Name} has a constraint solver diagnostic")
    constraints = []
    dimensions = {}
    geometry = [[item.TypeId, vector(item.StartPoint), vector(item.EndPoint)]
                for item in sketch.Geometry]
    for index, constraint in enumerate(sketch.Constraints):
        constraints.append([constraint.Type, constraint.First, constraint.FirstPos,
                            constraint.Second, constraint.SecondPos, constraint.Name])
        if constraint.Name:
            require(constraint.Name not in dimensions, f"{sketch.Name} has duplicate dimensions")
            dimensions[constraint.Name] = sketch.getDatum(index).Value
    require(dimensions and all(isfinite(value) for value in dimensions.values()),
            f"{sketch.Name} lacks finite named dimensions")
    return {"constraints": constraints, "dimensions_mm": dimensions, "geometry": geometry,
            "expressions": dict(sketch.ExpressionEngine), "placement": placement(sketch)}


def placement(obj):
    return vector(obj.Placement.Base) + list(obj.Placement.Rotation.Q)


def inspect_native(doc, kit):
    for obj in doc.Objects:
        if obj.TypeId in FEATURES | {"Sketcher::SketchObject"}:
            obj.touch()
    doc.recompute()
    for obj in doc.Objects:
        require(obj.TypeId in NATIVE_TYPES, f"Unexpected native object {obj.Name}: {obj.TypeId}")
        require(not {"invalid", "error", "recompute", "touched", "restore"}
                .intersection(state.lower() for state in obj.State),
                f"{obj.Name} failed recompute: {obj.State}")

    sizing = doc.getObject("Sizing")
    require(sizing and sizing.TypeId == "App::VarSet", "Missing native sizing control")
    expressions = dict(sizing.ExpressionEngine)
    require("OverallWidth" in expressions, "OverallWidth lacks the sizing expression")
    width = sizing.OverallWidth.Value
    near(sizing.ShoeWidth, kit.width, "Sizing.ShoeWidth")
    near(width, 2 * kit.width + 26, "Sizing.OverallWidth")
    bodies = {obj.Name: obj for obj in doc.Objects if obj.TypeId == "PartDesign::Body"}
    groups = {obj.Name: obj for obj in doc.Objects if obj.TypeId == "App::DocumentObjectGroup"}
    require(set(bodies) == set(BODIES) and set(groups) == set(BODY_GROUPS),
            "Native body or group inventory differs from the plan")
    for group, names in BODY_GROUPS.items():
        require(tuple(body.Name for body in groups[group].Group) == names,
                f"{group} has unexpected membership")

    result = {"shoe_width_mm": sizing.ShoeWidth, "rack_width_mm": width,
              "sizing_expressions": expressions, "bodies": {}}
    for name in BODIES:
        body = bodies[name]
        history = []
        features = [obj for obj in body.Group if obj.TypeId in FEATURES]
        sketches = [obj for obj in body.Group if obj.TypeId == "Sketcher::SketchObject"]
        require(features and sketches and body.Tip == features[-1],
                f"{name} lacks editable tip history")
        require(body.Visibility and body.Tip.Visibility
                and all(not obj.Visibility for obj in features[:-1] + sketches),
                f"{name} does not show only its final tip")
        profiles = []
        for feature in features:
            require_solid(feature.Shape, feature.Name)
            entry = {"name": feature.Name, "type": feature.TypeId,
                     "expressions": dict(feature.ExpressionEngine)}
            if feature.TypeId in {"PartDesign::Pad", "PartDesign::Pocket"}:
                sketch = feature.Profile[0]
                require(sketch in sketches, f"{feature.Name} lacks its native profile")
                profiles.append(sketch.Name)
                entry.update(profile=sketch.Name, length_mm=feature.Length.Value,
                             reversed=feature.Reversed, sketch=inspect_sketch(sketch))
            history.append(entry)
        require(profiles == [obj.Name for obj in sketches], f"{name} has unexpected profiles")
        shape = body.Shape
        require_solid(shape, name)
        body_expressions = dict(body.ExpressionEngine)
        if name != "RearStabilizer":
            right = name.endswith("R")
            near(body.Placement.Base.x, width if right else 0, f"{name} assembly X")
            if right:
                require("Placement.Base.x" in {key.lstrip(".") for key in body_expressions},
                        f"{name} lacks its width placement expression")
        else:
            near(shape.BoundBox.XLength, width + 2 * kit.exterior_projection,
                 "RearStabilizer configured span")
            require(any("Sizing.OverallWidth" in value for entry in history
                        for value in entry.get("sketch", {}).get("expressions", {}).values()),
                    "RearStabilizer lacks its width constraint expressions")
        result["bodies"][name] = {
            **shape_record(shape), "placement": placement(body),
            "tip": body.Tip.Name, "history": history, "expressions": body_expressions,
        }
    return result


def compare_records(actual, expected, label):
    if isinstance(expected, dict):
        require(actual.keys() == expected.keys(), f"{label} changed record fields")
        for key, value in expected.items():
            if key == "volume_mm3":
                require(isclose(actual[key], value, rel_tol=VOLUME_REL),
                        f"{label} changed volume")
            else:
                compare_records(actual[key], value, f"{label}/{key}")
    elif isinstance(expected, list):
        require(len(actual) == len(expected), f"{label} changed record length")
        for index, (value, target) in enumerate(zip(actual, expected)):
            compare_records(value, target, f"{label}/{index}")
    elif isinstance(expected, float):
        near(actual, expected, label)
    else:
        require(actual == expected, f"{label} changed from {expected!r} to {actual!r}")


def pose(name, shape):
    posed = shape.copy()
    if name == "RearStabilizer":
        axis, angle = App.Vector(1, 0, 0), -90
    else:
        axis, angle = App.Vector(0, 1, 0), 90 if name.endswith("R") else -90
    posed.rotate(App.Vector(), axis, angle)
    box = posed.BoundBox
    posed.translate(App.Vector((BED - box.XMin - box.XMax) / 2,
                               (BED - box.YMin - box.YMax) / 2, -box.ZMin))
    return posed


def bed_extents(shape, label):
    limits = bounds(shape)
    extents = [limits[index + 3] - limits[index] for index in range(3)]
    near_values([(limits[index] + limits[index + 3]) / 2 for index in range(2)],
                [BED / 2, BED / 2], f"{label} XY center")
    near(limits[2], 0, f"{label} bed plane")
    require(all(0 < size <= BED for size in extents)
            and min(limits[:2]) >= 0 and max(limits[3:5]) <= BED,
            f"{label} exceeds the P2S nominal build volume: {extents}")
    return extents


def nonempty(path):
    require(path.is_file() and path.stat().st_size > 0, f"Missing or empty output {path}")


def inspect_exports(doc, posed, directory):
    directory.mkdir()
    stls = {}
    for name, shape in posed.items():
        path = directory / f"{name}.stl"
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05,
                                      AngularDeflection=0.1, Relative=False)
        mesh.write(str(path))
        nonempty(path)
        reopened = Mesh.Mesh(str(path))
        require(reopened.isSolid() and not reopened.hasNonManifolds()
                and not reopened.hasSelfIntersections()
                and isfinite(reopened.Volume) and reopened.Volume > 0,
                f"{path.name} must be a closed positive manifold without self-intersections")
        require(mesh.CountFacets == reopened.CountFacets
                and isclose(reopened.Volume, shape.Volume, rel_tol=VOLUME_REL),
                f"{path.name} differs from its export source")
        near_values(bounds(reopened), bounds(shape), f"{path.name} STL bounds", MESH_TOL)
        bed_extents(reopened, path.name)
        stls[name] = {"bounds_mm": bounds(reopened), "volume_mm3": reopened.Volume,
                      "facets": reopened.CountFacets, "closed_manifold": True}

    step_path = directory / f"{STEM}.step"
    bodies = [doc.getObject(name) for name in BODIES]
    Part.export(bodies, str(step_path))
    nonempty(step_path)
    solids = list(Part.read(str(step_path)).Solids)
    require(len(solids) == len(bodies), "STEP does not contain nine assembly solids")
    step = {}
    for body in bodies:
        shape = body.Shape
        matches = [item for item in solids if all(
            abs(value - target) <= LENGTH_TOL
            for value, target in zip(bounds(item), bounds(shape))
        )]
        require(len(matches) == 1, f"STEP position does not uniquely identify {body.Name}")
        solid = matches[0]
        require_solid(solid, f"STEP {body.Name}")
        common = shape.common(solid).Volume
        require(isclose(solid.Volume, shape.Volume, rel_tol=VOLUME_REL)
                and isclose(common, shape.Volume, rel_tol=VOLUME_REL)
                and isclose(common, solid.Volume, rel_tol=VOLUME_REL),
                f"STEP geometry does not match {body.Name}")
        step[body.Name] = shape_record(solid)
        solids.remove(solid)
    return {"stl": stls, "step": step}


def outline(wire):
    return [[vertex.Point.x, vertex.Point.y] for vertex in wire.OrderedVertexes]


def hull(points):
    ordered = sorted(set((round(x, 7), round(y, 7)) for x, y in points))

    def half(sequence):
        chain = []
        for x, y in sequence:
            while len(chain) >= 2:
                (a, b), (c, e) = chain[-2:]
                if (c - a) * (y - b) - (e - b) * (x - a) > EPS:
                    break
                chain.pop()
            chain.append((x, y))
        return chain

    polygon = half(ordered)[:-1] + half(reversed(ordered))[:-1]
    require(len(polygon) >= 3, "Bed contact has no support polygon")
    return polygon


def support_margin(polygon, center):
    x, y = center
    return min(((c - a) * (y - b) - (e - b) * (x - a)) / hypot(c - a, e - b)
               for (a, b), (c, e) in zip(polygon, polygon[1:] + polygon[:1]))


def chord_widths(loops):
    """Measure interior chords between successive profile vertex coordinates."""
    widths = []
    for axis in (0, 1):
        coordinates = sorted(set(round(point[axis], 7) for loop in loops for point in loop))
        smallest = []
        for start, end in zip(coordinates, coordinates[1:]):
            fixed = (start + end) / 2
            crossings = []
            for loop in loops:
                for first, second in zip(loop, loop[1:] + loop[:1]):
                    a, b = first[axis], second[axis]
                    if min(a, b) < fixed < max(a, b):
                        t = (fixed - a) / (b - a)
                        other = 1 - axis
                        crossings.append(first[other] + t * (second[other] - first[other]))
            crossings.sort()
            require(len(crossings) % 2 == 0, "Odd number of bed contour crossings")
            smallest.extend(b - a for a, b in zip(crossings[::2], crossings[1::2]))
        require(smallest, "Bed contact lacks measurable transverse chords")
        widths.append(min(smallest))
    return widths


def bed_islands(shape, label):
    faces = [face for face in shape.Faces
             if abs(face.BoundBox.ZMin) < EPS and abs(face.BoundBox.ZMax) < EPS]
    require(faces, f"{label} lacks positive-area planar bed contact")
    if len(faces) > 1:
        faces = faces[0].multiFuse(faces[1:]).removeSplitter().Faces
    result = []
    for face in faces:
        outer = outline(face.OuterWire)
        holes = [outline(wire) for wire in face.Wires if not wire.isSame(face.OuterWire)]
        result.append({
            "area_mm2": face.Area, "outer_mm": outer, "holes_mm": holes,
            "support_polygon_mm": hull(outer),
            "xy_extents_mm": [face.BoundBox.XLength, face.BoundBox.YLength],
            "minimum_sampled_xy_chords_mm": chord_widths([outer, *holes]),
        })
    return faces, result


def inspect_plate(name, shape):
    extents = bed_extents(shape, name)
    faces, islands = bed_islands(shape, name)
    planes = sorted({round(vertex.Point.z, 7) for vertex in shape.Vertexes})
    heights = {round(min(layer * LAYER, extents[2]), 7) for layer in (1, 2)}
    heights.update(planes[1:])
    heights.update((a + b) / 2 for a, b in zip(planes, planes[1:]))
    joins = {}
    growth = []
    interval_volume = {}
    for z in sorted(heights):
        if z <= EPS:
            continue
        printed = shape if z >= extents[2] - EPS else shape.common(Part.makeBox(BED, BED, z))
        require(printed.Solids, f"{name} has no material below Z{z:g}")
        groups = []
        claimed = set()
        for solid in printed.Solids:
            indices = tuple(index for index, face in enumerate(faces)
                            if solid.common(face).Area > EPS)
            require(indices, f"{name} has floating material below Z{z:g}")
            require(not claimed.intersection(indices), f"{name} has shared island assignment")
            claimed.update(indices)
            polygon = hull(point for index in indices for point in islands[index]["outer_mm"])
            center = vector(solid.CenterOfMass)[:2]
            margin = support_margin(polygon, center)
            require(margin > 0, f"{name} has unstable growth below Z{z:g}: {margin:g} mm")
            for index in indices:
                if len(indices) > 1 and index not in joins:
                    joins[index] = z
            if indices in interval_volume:
                before_z, before_volume = interval_volume[indices]
            else:
                before_z, before_volume = 0, 0
            groups.append({"island_indices": indices, "center_xy_mm": center,
                           "margin_mm": margin, "volume_mm3": solid.Volume,
                           "mean_growth_area_mm2": (solid.Volume - before_volume) / (z - before_z)})
            interval_volume[indices] = z, solid.Volume
        require(len(claimed) == len(islands), f"{name} has an untracked bed island below Z{z:g}")
        growth.append({"z_mm": z, "supported_regions": groups})

    for index, island in enumerate(islands):
        island["first_sample_joined_to_other_islands_mm"] = joins.get(index)

    overhangs = []
    for face in shape.Faces:
        u0, u1, v0, v1 = face.ParameterRange
        normal = face.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        if normal.z < -EPS and face.BoundBox.ZMax > EPS:
            overhangs.append({"bounds_mm": bounds(face), "area_mm2": face.Area,
                              "downward_normal_z": normal.z,
                              "horizontal": abs(normal.z + 1) <= EPS})
    return {"extents_mm": extents, "volume_cm3": shape.Volume / 1000,
            "bed_islands": islands, "growth": growth, "feature_planes_mm": planes,
            "downward_faces_to_review_in_slicer": overhangs,
            "nominal_center_to_edge_clearance_mm": [(BED - side) / 2 for side in extents[:2]]}


def copy_pairs(doc, shapes):
    pairs = []
    for family in ("RailLock", "StackClip"):
        for first_suffix, second_suffix in (("FL", "RR"), ("FR", "RL")):
            first, second = family + first_suffix, family + second_suffix
            moved = shapes[first].copy()
            moved.rotate(App.Vector(), App.Vector(0, 0, 1), 180)
            translations = [doc.getObject(name).Placement.Base for name in (first, second)]
            offset = translations[0] + translations[1]
            moved.translate(offset)
            other = shapes[second]
            near_values(bounds(moved), bounds(other), f"{first}/{second} rigid copy")
            volume = moved.common(other).Volume
            require(isclose(volume, moved.Volume, rel_tol=VOLUME_REL)
                    and isclose(volume, other.Volume, rel_tol=VOLUME_REL),
                    f"{first}/{second} do not match by the expected rigid transform")
            pairs.append({"source": first, "matching_body": second, "rotate_z_deg": 180,
                          "translation_mm": vector(offset)})
    return pairs


def inspect_manufacturing(doc, posed, shapes):
    plates = {name: inspect_plate(name, shape) for name, shape in posed.items()}
    volumes = {group: sum(plates[name]["volume_cm3"] for name in names)
               for group, names in BODY_GROUPS.items()}
    totals = [{"levels": count, "RailLocks": 4 * count, "RearBrace": count,
               "StackClips": 4 * (count - 1),
               "modeled_volume_cm3": count * (volumes["RailLocks"] + volumes["RearBrace"])
               + (count - 1) * volumes["StackClips"]}
              for count in range(1, 6)]
    return {"plates": plates, "rigid_copies": copy_pairs(doc, shapes), "volumes_cm3": volumes,
            "quantities_and_volume": totals, "assumed_layer_mm": LAYER,
            "profile": "indoor PLA, one part per plate, AMS 2 Pro",
            "poses": {"RearStabilizer": "rear Y-max face down",
                      "left": "exterior X-min face down", "right": "exterior X-max face down"},
            "plate_center_mm": [BED / 2, BED / 2]}


def inspect_candidate(assembly, kit, path, *, exports=False, check_fit=False):
    model = path / MODEL
    model.parent.mkdir(parents=True)
    doc = assembly(kit)
    try:
        built = inspect_native(doc, kit)
        doc.saveAs(str(model))
    finally:
        App.closeDocument(doc.Name)
    nonempty(model)
    doc = App.openDocument(str(model))
    require(doc is not None, f"Could not reopen {model}")
    try:
        reopened = inspect_native(doc, kit)
        compare_records(reopened, built, "Save and reopen")
        result = {"native": reopened, "persistence_verified": True}
        if exports or check_fit:
            shapes = {name: doc.getObject(name).Shape.copy() for name in BODIES}
        if exports:
            posed = {name: pose(name, shape) for name, shape in shapes.items()}
            result["exports"] = inspect_exports(doc, posed, path / "exports")
            result["manufacturing"] = inspect_manufacturing(doc, posed, shapes)
        if check_fit:
            from stabilizers.fit_checks import inspect_fit
            from stabilizers.stack_checks import inspect_nominal_stack

            for name, check in (("fit", inspect_fit), ("stack", inspect_nominal_stack)):
                evidence = check(kit.width, shapes)
                require(isinstance(evidence, dict) and evidence, f"Missing required {name} evidence")
                result[name] = evidence
        return result
    finally:
        App.closeDocument(doc.Name)


def inspect_width_drive(stage, kit, cases):
    doc = App.openDocument(str(stage / "baseline" / MODEL))
    require(doc is not None, "Could not reopen kit for native sizing drive")
    records = []
    try:
        for width in (WIDTH_MIN, WIDTH_MAX, kit.width):
            doc.getObject("Sizing").ShoeWidth = width
            native = inspect_native(doc, replace(kit, width=width))
            compare_records(native, cases[width]["native"], f"Native sizing drive W{width:g}")
            records.append({"shoe_width_mm": width, "rack_width_mm": native["rack_width_mm"],
                            "matched_regenerated_native": True})
    finally:
        App.closeDocument(doc.Name)
    return records


def inspect_run(assembly, kit, stage, mode):
    """Build and inspect only this run's staged result set."""
    require(mode in {"build", "validate"}, f"Unsupported stabilizer mode {mode}")
    checks = mode == "validate"
    baseline = inspect_candidate(assembly, kit, stage / "baseline", exports=checks,
                                 check_fit=checks)
    results = {"baseline": baseline}
    pending = {
        "gui": "Interactive FreeCAD editing was not inspected.",
        "slicer": "Profile exclusions, toolpaths, supports, brim and usable plate fit await slicing.",
        "physical": "Adhesion, fit, stiffness and release await the staged PLA trial.",
    }
    if checks:
        repeat = inspect_candidate(assembly, kit, stage / "repeat")
        compare_records(repeat["native"], baseline["native"], "Independent repeat")
        results["repeat"] = repeat
        cases = {kit.width: baseline}
        for width in (WIDTH_MIN, WIDTH_REFERENCE, WIDTH_MAX):
            if width not in cases:
                cases[width] = inspect_candidate(
                    assembly, replace(kit, width=width), stage / f"width-{width:g}",
                    exports=True, check_fit=True,
                )
        results["widths"] = {f"{width:g}": value for width, value in cases.items()}
        results["native_width_drive"] = inspect_width_drive(stage, kit, cases)
    else:
        pending["validation"] = "Build staging performs native persistence checks. Full validation remains pending."
    return {
        "parameters": asdict(kit),
        "criteria": {"bodies": BODIES, "groups": BODY_GROUPS, "length_mm": LENGTH_TOL,
                     "relative_volume": VOLUME_REL, "unintended_interference_mm3": INTERFERENCE,
                     "mesh_bounds_mm": MESH_TOL, "nominal_p2s_mm": [BED] * 3,
                     "sketch_degrees_of_freedom": 0},
        "results": results, "pending": pending,
    }
