"""FreeCAD console entry. All modeling and inspection happens inside FreeCAD."""
import json
import os
import sys
import traceback
from dataclasses import asdict, replace
from pathlib import Path

import FreeCAD as App
import Part
import PartDesign
import Sketcher

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parameters as p
from components import floor, frame, rail


def profile_builder(doc, body, d, is_rail=False):
    """Lock each shared vertex by two named dimensions, keeping span parametric."""
    def feature(name, loops, length, offset=0, pocket=False, x_expressions=None,
                x_placement=None):
        x_expressions = x_expressions or {}
        sketch = body.newObject("Sketcher::SketchObject", name + "Profile")
        x_offset = x_placement[0] if x_placement else 0
        sketch.Placement = App.Placement(App.Vector(x_offset, 0, offset), App.Rotation())
        if x_placement:
            sketch.setExpression("Placement.Base.x", x_placement[1])
        edges, constraints, labels = [], [], {}
        for loop_index, loop in enumerate(loops):
            start = len(edges)
            points = [App.Vector(u, v, 0) for u, v in loop]
            for j, a in enumerate(points):
                i = start + j
                nxt = (j + 1) % len(points)
                edges.append(Part.LineSegment(a, points[nxt]))
                constraints.append(Sketcher.Constraint("Coincident", i, 2, start + nxt, 1))
                for axis, value in (("X", a.x), ("Y", a.y)):
                    labels[len(constraints)] = (axis + str(i + 1), value,
                                               x_expressions.get((loop_index, j)) if axis == "X" else None)
                    constraints.append(Sketcher.Constraint("Distance" + axis, i, 1, value))
        sketch.addGeometry(edges, False)
        sketch.addConstraint(constraints)
        for index, (label, value, expression) in labels.items():
            sketch.renameConstraint(index, label)
            if is_rail and label.startswith("X") and value > d.width / 2:
                expression = f"Sizing.OverallWidth - {d.width - value} mm"
            if expression:
                sketch.setExpression("Constraints." + label, expression)
        doc.recompute()
        kind = "Pocket" if pocket else "Pad"
        solid = body.newObject("PartDesign::" + kind, name)
        solid.Profile = sketch
        solid.Length = length
        solid.Reversed = pocket
        doc.recompute()
        sketch.Visibility = False
        for other in body.Group:
            if other != solid and other.TypeId in ("PartDesign::Pad", "PartDesign::Pocket"):
                other.Visibility = False
        solid.Visibility = True

    return feature


def assembly(d):
    doc = App.newDocument("ModularShoeRack")
    sizing = doc.addObject("App::VarSet", "Sizing")
    sizing.addProperty("App::PropertyFloatConstraint", "ShoeWidth", "Fit",
                       "External shoe width in millimeters")
    sizing.ShoeWidth = (d.shoe, p.SHOE_MIN, p.SHOE_MAX, 0.1)
    for key, value in (("SideThickness", d.side),
                       ("ClearWidth", d.clear), ("OverallWidth", d.width),
                       ("PanelWidth", d.panel_width)):
        sizing.addProperty("App::PropertyLength", key, "Fit")
        setattr(sizing, key, value)
    sizing.setEditorMode("SideThickness", 1)
    sizing.setExpression("ClearWidth", f"2 mm * ShoeWidth + {d.gap + 2 * d.margin} mm")
    sizing.setExpression("OverallWidth", "ClearWidth + 2 * SideThickness")
    sizing.setExpression("PanelWidth", f"ClearWidth - {2 * d.grid_clearance} mm")
    frames = doc.addObject("App::DocumentObjectGroup", "Frames")
    rails = doc.addObject("App::DocumentObjectGroup", "Rails")
    floor_group = doc.addObject("App::DocumentObjectGroup", "Floor")
    for index, name in enumerate(p.BODIES):
        body = doc.addObject("PartDesign::Body", name)
        if name in p.FRAMES:
            frames.addObject(body)
            frame.build(d, profile_builder(doc, body, d))
            sign = -1 if index == 0 else 1
            base = App.Vector(d.side, d.depth, 0) if index == 0 else App.Vector(d.width-d.side, 0, 0)
            rotation = App.Rotation(App.Vector(0, sign, 0), App.Vector(0, 0, 1),
                                    App.Vector(sign, 0, 0), "ZXY")
            body.Placement = App.Placement(base, rotation)
            if index == 1:
                body.setExpression("Placement.Base.x", "Sizing.OverallWidth - Sizing.SideThickness")
        elif name in p.RAILS:
            rails.addObject(body)
            rail.build(d, profile_builder(doc, body, d, True))
            body.Placement = App.Placement(App.Vector(0, d.seats[p.RAILS.index(name)], d.bottom), App.Rotation())
        else:
            floor_group.addObject(body)
            floor.build(d, profile_builder(doc, body, d))
            body.Placement = App.Placement(
                App.Vector(d.width - d.side - d.grid_clearance, 0, d.sole),
                App.Rotation(App.Vector(0, 1, 0), 180),
            )
            body.setExpression("Placement.Base.x",
                               f"Sizing.OverallWidth - Sizing.SideThickness - {d.grid_clearance} mm")
        doc.recompute()
    return doc


def execute():
    from validate import inspect_candidate, compare, manufacturing
    stage = Path(os.environ["RACK_STAGE"])
    mode = os.environ["RACK_MODE"]
    d = p.Dimensions()
    results = {}
    baseline = inspect_candidate(assembly, d, stage / "baseline", mode == "validate")
    results["baseline"] = baseline
    if mode == "validate":
        alternate_web = p.HEAVY if d.web == p.LIGHT else p.LIGHT
        for key, case in (("repeat", d), ("narrow", replace(d, shoe=p.SHOE_MIN)),
                          ("wide", replace(d, shoe=p.SHOE_MAX)),
                          ("alternate", replace(d, web=alternate_web))):
            results[key] = inspect_candidate(assembly, case, stage / key, True)
        if d.shoe != 105:
            results["reference"] = inspect_candidate(assembly, replace(d, shoe=105),
                                                      stage / "reference", True)
        compare(results, stage / "baseline" / "models" / "modular_shoe_rack.FCStd")
        results["manufacturing"] = manufacturing(stage, results)
    report = {
        "runtime": App.Version(),
        "parameters": asdict(d),
        "criteria": {k: v for k, v in vars(p).items() if k.isupper()},
        "results": results,
        "pending": ["GUI and Windows interoperability", "profile, slice, grams and adhesion",
                    "shoe fit, assembly, wear, racking, deflection, creep and tip resistance"],
    }
    (stage / "result.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print("\nRACK_COMPLETE", flush=True)


if "RACK_STAGE" in os.environ:
    try:
        execute()
    except Exception:
        # A re-raised import error makes the console retry the script.
        # The runner rejects the traceback and absent completion marker.
        traceback.print_exc()
