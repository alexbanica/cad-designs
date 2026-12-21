"""FreeCAD console entry. All modeling and inspection happens inside FreeCAD."""
import json
import os
import sys
import traceback
from dataclasses import asdict
from pathlib import Path

import FreeCAD as App
import Part
import PartDesign
import Sketcher

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parameters as p
from components import frame, rail


def profile_builder(doc, body, d, is_rail):
    """Lock each shared vertex by two named dimensions, keeping span parametric."""
    def feature(name, loops, length, offset=0, pocket=False):
        sketch = body.newObject("Sketcher::SketchObject", name + "Profile")
        sketch.Placement = App.Placement(App.Vector(0, 0, offset), App.Rotation())
        edges, constraints, labels = [], [], {}
        for loop in loops:
            start = len(edges)
            points = [App.Vector(u, v, 0) for u, v in loop]
            for j, a in enumerate(points):
                i = start + j
                nxt = (j + 1) % len(points)
                edges.append(Part.LineSegment(a, points[nxt]))
                constraints.append(Sketcher.Constraint("Coincident", i, 2, start + nxt, 1))
                for axis, value in (("X", a.x), ("Y", a.y)):
                    labels[len(constraints)] = (axis + str(i + 1), value)
                    constraints.append(Sketcher.Constraint("Distance" + axis, i, 1, value))
        sketch.addGeometry(edges, False)
        sketch.addConstraint(constraints)
        for index, (label, value) in labels.items():
            sketch.renameConstraint(index, label)
            if is_rail and label.startswith("X") and value > d.width / 2:
                sketch.setExpression("Constraints." + label,
                                     f"Sizing.OverallWidth - {d.width - value} mm")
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
    for key, value in (("ShoeWidth", d.shoe), ("SideThickness", d.side),
                       ("ClearWidth", d.clear), ("OverallWidth", d.width)):
        sizing.addProperty("App::PropertyLength", key, "Fit")
        setattr(sizing, key, value)
    sizing.setEditorMode("SideThickness", 1)
    sizing.setExpression("ClearWidth", f"2 * ShoeWidth + {d.gap + 2 * d.margin} mm")
    sizing.setExpression("OverallWidth", "ClearWidth + 2 * SideThickness")
    frames = doc.addObject("App::DocumentObjectGroup", "Frames")
    rails = doc.addObject("App::DocumentObjectGroup", "Rails")
    for index, name in enumerate(p.BODIES):
        body = doc.addObject("PartDesign::Body", name)
        if index < 2:
            frames.addObject(body)
            frame.build(d, profile_builder(doc, body, d, False))
            sign = -1 if index == 0 else 1
            base = App.Vector(d.side, d.depth, 0) if index == 0 else App.Vector(d.width-d.side, 0, 0)
            rotation = App.Rotation(App.Vector(0, sign, 0), App.Vector(0, 0, 1),
                                    App.Vector(sign, 0, 0), "ZXY")
            body.Placement = App.Placement(base, rotation)
            if index == 1:
                body.setExpression("Placement.Base.x", "Sizing.OverallWidth - Sizing.SideThickness")
        else:
            rails.addObject(body)
            rail.build(d, profile_builder(doc, body, d, True))
            body.Placement = App.Placement(App.Vector(0, d.seats[index-2], d.bottom), App.Rotation())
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
        for key, case in (("repeat", d), ("narrow", p.Dimensions(110)),
                          ("heavy", p.Dimensions(web=p.HEAVY))):
            results[key] = inspect_candidate(assembly, case, stage / key, True)
        if d.shoe != 115:
            results["reference"] = inspect_candidate(assembly, p.Dimensions(115),
                                                      stage / "reference", True)
        compare(results)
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
