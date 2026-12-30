"""Audit native parametric history, placed solids, fit and exchange files."""
from itertools import combinations
from math import isfinite

import Part

from geometry import bounds, clear, move, near, require
import parameters as p
import bridge_checks
import rack_checks


def qualified():
    """Reference values independent of derived geometry. Requalify before changing these."""
    require(p.BODIES == ("Rack", "FrameLeft", "FrameRight", "BarFront", "BarRear"),
            "unexpected component list")
    require(p.HEIGHTS == {"baseline": 50, "repeat": 50, "guide45": 45}, "guide cases")
    require(p.DRIVE == (20.9,115.3,80) and p.DESKTOP == (41.9,178.75,125), "devices")
    require(p.PLUG == (16,12) and p.APPROACH == 30, "illustrative USB approach")
    require(p.BAR_Y == (0,108.9) and p.CATCH_ZONE == (19,103.9), "bridge alignment")
    for keys, values in (
        ("BASE BAY DEPTH PITCH OUTER DIVIDER GUIDE GUIDE_H STOP FRONT REAR W D CX CY",
         (3,22.5,116.9,28,3,5.5,16,50,3,3,119.9,112.5,122.9,56.25,61.45)),
        ("PLAY_X PLAY_Y DENSITY DRIVE_G STOP_ROOT", (.8,.8,.00125,260,1)),
        ("BRIDGE_W INNER FRAME_W FOOT FOOT_H LOWER_GAP AIR BAR_Z RISE BAR_H BAR_D",
         (138.5,118.5,10,160,6,6,30,155,165,10,14)),
        ("SLIDE JOINT ENGAGE ROOT DIM NOISE MESH_DEFLECTION MESH_BOUND REPEAT_REL MESH_REL PLATE",
         (.25,.30,1,1,.01,1e-6,.05,.1,.00001,.01,256)),
    ):
        for key, expected in zip(keys.split(), values, strict=True):
            near(getattr(p, key), expected, key, 1e-12)


def solid(shape, name):
    require(not shape.isNull() and shape.isValid() and len(shape.Solids) == 1
            and shape.Volume > 0 and isfinite(shape.Volume), name+" invalid solid")


def inspect_native(doc, guide_height):
    doc.recompute()
    bodies = {b.Name: b for b in doc.Objects if b.TypeId == "PartDesign::Body"}
    require(set(bodies) == set(p.BODIES), "unexpected body set")
    history = {}
    for name, body in bodies.items():
        features = []
        for obj in body.Group:
            require(obj.isValid() and "Invalid" not in obj.State, f"{obj.Name}: {obj.State}")
            if obj.TypeId == "Sketcher::SketchObject":
                require(obj.solve() == 0 and obj.DoF == 0 and not obj.ConflictingConstraints
                        and not obj.RedundantConstraints and not obj.PartiallyRedundantConstraints
                        and not obj.MalformedConstraints, f"{obj.Name}: unsolved sketch {obj.DoF}")
                features.append((obj.Name, obj.TypeId, obj.ConstraintCount, obj.DoF,
                                 len(obj.ExpressionEngine)))
            else:
                require(obj.TypeId in ("PartDesign::Pad", "PartDesign::Pocket"),
                        f"{obj.Name} unexpected feature")
                solid(obj.Shape, obj.Name)
                features.append((obj.Name, obj.TypeId, obj.Length.Value))
        require(features and body.Tip.Name == features[-1][0] and
                len(features) == 2*sum(f[1] == "Sketcher::SketchObject" for f in features),
                f"{name}: history/Tip")
        solid(body.Shape, name)
        history[name] = dict(features=features, tip=body.Tip.Name, volume=body.Shape.Volume,
                             bounds=bounds(body.Shape), placement=list(body.Placement.Base))
    shapes = {k: b.Shape.Solids[0] for k, b in bodies.items()}
    print("Assembly bounds", {k: bounds(s) for k,s in shapes.items()}, flush=True)
    for a, b in combinations(shapes, 2):
        clear(shapes[a], shapes[b], a+" and "+b)
    for name, body in bodies.items():
        expected = (0, 0, p.RISE if name == "Rack" else 0)
        for actual, nominal in zip(history[name]["placement"], expected):
            near(actual, nominal, name+" assembly translation")
        near(body.Placement.Rotation.Angle, 0, name+" assembly rotation", 1e-8)
    local = dict(shapes, Rack=move(shapes["Rack"], dz=-p.RISE))
    print("Checking rack", flush=True)
    evidence = {"bodies": history, "rack": rack_checks.check(local, guide_height)}
    print("Checking bridge", flush=True)
    evidence["bridge"] = bridge_checks.check(local)
    return shapes, evidence


def compare(left, right, path=""):
    """Match related evidence recursively without comparing file serialization."""
    if isinstance(left, dict):
        require(left.keys() == right.keys(), path+" keys")
        for key, value in left.items():
            compare(value, right[key], path+"/"+str(key))
    elif isinstance(left, (tuple, list)):
        for i, (a, b) in enumerate(zip(left, right, strict=True)):
            compare(a, b, path+"/"+str(i))
    elif isinstance(left, float):
        tol = abs(left)*p.REPEAT_REL if path.endswith("/volume") else 1e-7
        near(right, left, path, tol)
    else:
        require(left == right, path+" differs")


def step(shapes, path):
    Part.makeCompound(list(shapes.values())).exportStep(str(path))
    remaining = list(Part.read(str(path)).Solids)
    require(len(remaining) == len(p.BODIES), "STEP count")
    result = {}
    for name, shape in shapes.items():
        target = bounds(shape)
        match = min(remaining, key=lambda s: sum(abs(a-b) for a,b in zip(bounds(s), target)))
        solid(match, name+" STEP")
        for value, expected in zip(bounds(match), target):
            near(value, expected, name+" STEP placement")
        near(match.Volume, shape.Volume, name+" STEP volume", shape.Volume*p.REPEAT_REL)
        result[name] = dict(bounds=bounds(match), volume=match.Volume)
        remaining.remove(match)
    return result
