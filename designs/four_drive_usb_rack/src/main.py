"""FreeCAD console entry. Never write directly to an installed output path."""
import hashlib

import FreeCAD as App
import Part

from components import bridge, clips, rack
from geometry import move, near, require
import manufacturing
import parameters as p
from validate import compare, inspect_native, qualified, step


def assembly(alternate):
    doc = App.newDocument("FourDriveRack")
    bodies = {}
    for group, names in (("DriveCarrier", p.BODIES[:1]), ("HubRetainers", p.BODIES[1:3]),
                         ("ShelfBridge", p.BODIES[3:])):
        folder = doc.addObject("App::DocumentObjectGroup", group)
        for name in names:
            body = doc.addObject("PartDesign::Body", name)
            folder.addObject(body)
            bodies[name] = body
    rack.build(bodies)
    clips.build(bodies, alternate)
    bridge.build(bodies)
    for name in p.BODIES[:3]:
        bodies[name].Placement = App.Placement(App.Vector(0, 0, p.RISE), App.Rotation())
    doc.recompute()
    return doc


def candidate(root, alternate):
    print("Creating", root.name, flush=True)
    model = root / "models/FourDriveRack.FCStd"
    exports = root / "exports"
    model.parent.mkdir(parents=True)
    exports.mkdir()
    doc = assembly(alternate)
    _, original = inspect_native(doc, alternate)
    doc.saveAs(str(model))
    App.closeDocument(doc.Name)
    doc = App.openDocument(str(model))
    shapes, reopened = inspect_native(doc, alternate)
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
                step=exchange, print_poses=prints, alternate=alternate), copies


def run(stage, action):
    qualified()
    results = dict(parameters=p.inputs(), criteria={
        "native": "Seven editable connected solids, constrained sketches, save/reopen",
        "interfaces": "Full rack, clip and bridge checks in shelf and raised poses",
        "manufacturing": "Single closed oriented STL per body, CAD contacts and plate bounds",
        "exchange": "Seven placed STEP solids; tolerances in parameters",
    }, pending=["GUI", "Windows compatibility", "slicer profile, supports and toolpaths",
                "adhesion", "physical fit and cycles", "loading", "cooling", "shelf fit",
                "plug and cable access", "electrical operation"])
    if action != "alternate":
        results["baseline"], base = candidate(stage/"baseline", False)
    if action == "validate":
        results["repeat"], _ = candidate(stage/"repeat", False)
        compare(results["baseline"]["native"], results["repeat"]["native"])
        compare(results["baseline"]["print_poses"], results["repeat"]["print_poses"])
        results["repeat_matches"] = True
    if action != "build":
        results["alternate"], alt = candidate(stage/"alternate", True)
    if action == "validate":
        for name in p.BODIES:
            a = results["baseline"]["native"]["bodies"][name]
            b = results["alternate"]["native"]["bodies"][name]
            if name.startswith("Clip"):
                near(b["bounds"][5]-a["bounds"][5], 2., name+" alternate hook rise")
                require(abs(a["volume"]-b["volume"]) > p.NOISE, name+" substitution")
            else:
                compare(a, b)
                near(base[name].cut(alt[name]).Volume, 0, name+" unchanged", p.NOISE)
        import clip_checks
        installed = {name: alt[name] if name.startswith("Clip") else base[name]
                     for name in p.BODIES}
        for name in p.BODIES[:3]:
            installed[name] = move(installed[name], dz=-p.RISE)
        results["alternate_on_default"] = clip_checks.check(installed, True)
    return results
