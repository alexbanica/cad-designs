"""Audit native parametric history, placed solids, fit and exchange files."""
from itertools import combinations
from math import isfinite

import Part

from geometry import bounds, clear, move, near, require
import parameters as p
import bridge_checks
import clip_checks
import rack_checks


def qualified():
    """Reference values independent of derived geometry. Requalify before changing these."""
    for profile in p.PROFILES:
        p.profile(*profile)
    require(p.PROFILES == ((105,9,30), (95,9,30), (85,9,30), (85,8,32)), "hub sections")
    require(p.DRIVE == (20.9,80,115.3) and p.DESKTOP == (41.9,178.75,125), "devices")
    require(p.INDEX == (0,5,10) and p.PLUG == (16,12), "indexes or assumed plugs")
    require(p.RAIL == ((3,3), (7,3), (8.5,6), (1.5,6)), "unqualified rail")
    for keys, values in (
        ("TOOTH_X TOOTH_W TOOTH_D TOOTH_Y SEAT_DEPTH DENSITY DRIVE_G HUB_G",
         (24.75,2,3,3.5,1.25,.00125,260,45)),
        ("BASE BAY DEPTH PITCH OUTER DIVIDER GUIDE GUIDE_H WALL_Y WALL WALL_H STOP REAR_H W D",
         (3,22.5,81.6,28,3,5.5,16,50,21.8,3,26,3,8,112.5,109.4)),
        ("ARM_X ARM_W ARM_T HOOK NOSE V_PLAY FACE END_T END_D END_H END_PLAY",
         (4.75,5,2,1.6,.8,.5,.3,2,9,4,.5)),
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


def inspect_native(doc, alternate):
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
    local = dict(shapes)
    for name in p.BODIES[:3]:
        local[name] = move(shapes[name], dz=-p.RISE)
        near(history[name]["placement"][2], p.RISE, name+" assembly height")
    evidence = {"bodies": history}
    for key, module in (("rack", rack_checks), ("clips", clip_checks), ("bridge", bridge_checks)):
        print("Checking", key, flush=True)
        evidence[key] = module.check(local, alternate)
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
    require(len(remaining) == 7, "STEP count")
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
