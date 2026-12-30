"""FreeCAD console entry. Never write directly to an installed output path."""
import hashlib

import FreeCAD as App
import Part

from components import bridge, rack
from geometry import box, filled, near, require
import manufacturing
import parameters as p
from validate import compare, inspect_native, qualified, step


def assembly(guide_height):
    doc = App.newDocument("FourDriveRack")
    bodies = {}
    for group, names in (("DriveCarrier", ("Rack",)), ("ShelfBridge", p.BRIDGE)):
        folder = doc.addObject("App::DocumentObjectGroup", group)
        for name in names:
            body = doc.addObject("PartDesign::Body", name)
            folder.addObject(body)
            bodies[name] = body
    rack.build(bodies, guide_height)
    bridge.build(bodies)
    bodies["Rack"].Placement = App.Placement(App.Vector(0, 0, p.RISE), App.Rotation())
    doc.recompute()
    return doc


def candidate(root, guide_height):
    print("Creating", root.name, flush=True)
    model = root / "models/FourDriveRack.FCStd"
    exports = root / "exports"
    model.parent.mkdir(parents=True)
    exports.mkdir()
    doc = assembly(guide_height)
    _, original = inspect_native(doc, guide_height)
    doc.saveAs(str(model))
    App.closeDocument(doc.Name)
    doc = App.openDocument(str(model))
    shapes, reopened = inspect_native(doc, guide_height)
    compare(original, reopened)
    exchange = step(shapes, exports / "FourDriveRack.step")
    prints = {}
    for name, shape in shapes.items():
        print("Checking print", name, flush=True)
        prints[name] = manufacturing.stl(shape, name, exports / (name+".stl"))
    # Compare across documents using detached B-reps. FreeCAD's element-name
    # maps belong to their original documents and cannot be shared by booleans.
    copies = {}
    for name, shape in shapes.items():
        detached = Part.Shape()
        detached.importBrepFromString(shape.exportBrepToString())
        near(detached.Volume, shape.Volume, name+" detached volume", p.NOISE)
        copies[name] = detached.Solids[0]
    App.closeDocument(doc.Name)
    outputs = {str(f.relative_to(root)): hashlib.sha256(f.read_bytes()).hexdigest()
               for f in (model, *exports.iterdir())}
    return dict(outputs=outputs, native=reopened, before_save_matches_reopened=True,
                step=exchange, print_poses=prints, guide_height_mm=guide_height), copies


def compare_guides(base, variant):
    """Both racks occupy shelf coordinates. Account for the entire solid difference."""
    for name in p.BRIDGE:
        a, b = base[name], variant[name]
        for left, right in ((a, b), (b, a)):
            near(left.cut(right).Volume, 0, name+" changed", p.NOISE)
    tall, low = base["Rack"], variant["Rack"]
    near(low.cut(tall).Volume, 0, "guide45 added material", p.NOISE)
    removed = tall.cut(low)
    z = p.RISE+p.BASE+p.guide_height("guide45")
    delta = p.GUIDE_H-p.guide_height("guide45")
    caps = []
    for x, width in p.GUIDES:
        for y in (p.FRONT, p.REAR-p.GUIDE):
            cap = box(x, y, z, width, p.GUIDE, delta)
            filled(removed, cap, "removed guide cap")
            caps.append(cap.Volume)
    near(removed.Volume, sum(caps), "only guide caps removed", p.NOISE)
    require(len(removed.Solids) == 10, "expected ten separate guide caps")
    return dict(removed_caps=len(caps), removed_volume_mm3=removed.Volume,
                guide_reduction_mm=delta, bridge_unchanged=True)


def run(stage, action):
    qualified()
    results = dict(parameters=p.inputs(), criteria={
        "native": "Five editable connected solids, constrained sketches, save/reopen",
        "interfaces": "Long-edge drive play, lift, USB approaches and bridge in both poses",
        "manufacturing": "Single closed oriented STL per body, CAD contacts and plate bounds",
        "exchange": "Five placed STEP solids with tolerances in parameters",
    }, pending=["GUI", "Windows compatibility", "slicer profile, supports and toolpaths",
                "adhesion", "physical fit and cycles", "loading", "cooling", "shelf fit",
                "port offsets, corner radii, actual plugs and cable bends", "electrical operation"])
    results["baseline"], base = candidate(stage/"baseline", p.guide_height("baseline"))
    if action == "validate":
        results["repeat"], _ = candidate(stage/"repeat", p.guide_height("repeat"))
        for key in ("native", "print_poses", "step"):
            compare(results["baseline"][key], results["repeat"][key])
        results["repeat_matches"] = True
        results["guide45"], low = candidate(stage/"guide45", p.guide_height("guide45"))
        for name in p.BRIDGE:
            for key in ("step", "print_poses"):
                compare(results["baseline"][key][name], results["guide45"][key][name])
            compare(results["baseline"]["native"]["bodies"][name],
                    results["guide45"]["native"]["bodies"][name])
        results["guide45_comparison"] = compare_guides(base, low)
    return results
