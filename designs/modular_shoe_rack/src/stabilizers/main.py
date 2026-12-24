"""FreeCAD entry point and editable accessory assembly."""

from pathlib import Path
import json
import os
import sys
import traceback

import FreeCAD as App
import PartDesign
import Sketcher

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from components import rail_lock, rear_stabilizer, stack_clip
from stabilizers.parameters import BODY_GROUPS, KitDimensions, WIDTH_MAX, WIDTH_MIN
from stabilizers.reference import rack_builders


def assembly(kit):
    with rack_builders() as rack_source:
        rack = rack_source.p.Dimensions(shoe=kit.width)
    doc = App.newDocument("ModularShoeRackStabilizers")
    try:
        sizing = doc.addObject("App::VarSet", "Sizing")
        sizing.addProperty("App::PropertyFloatConstraint", "ShoeWidth", "Fit")
        sizing.ShoeWidth = (kit.width, WIDTH_MIN, WIDTH_MAX, 0.1)
        sizing.addProperty("App::PropertyLength", "OverallWidth", "Fit")
        sizing.setExpression("OverallWidth", f"2 mm * ShoeWidth + {rack.width - 2 * kit.width} mm")
        for group_name, names in BODY_GROUPS.items():
            group = doc.addObject("App::DocumentObjectGroup", group_name)
            for name in names:
                body = doc.addObject("PartDesign::Body", name)
                group.addObject(body)
                if group_name == "RailLocks":
                    rail_lock.build(body, rack, kit, name[-2:])
                elif group_name == "RearBrace":
                    rear_stabilizer.build(body, rack, kit)
                else:
                    stack_clip.build(body, rack, kit, name[-2:])
                doc.recompute()
        return doc
    except Exception:
        App.closeDocument(doc.Name)
        raise


def execute():
    from stabilizers.validate import inspect_run

    stage = Path(os.environ["STABILIZER_STAGE"])
    result = inspect_run(assembly, KitDimensions(), stage, os.environ["STABILIZER_MODE"])
    result["runtime"] = App.Version()
    (stage / "result.json").write_text(json.dumps(result, indent=2, allow_nan=False))
    print("STABILIZER_COMPLETE", flush=True)


if "STABILIZER_STAGE" in os.environ:
    try:
        execute()
    except Exception:
        traceback.print_exc()
