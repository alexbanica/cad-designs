"""Load the authoritative neighboring rack in a transient FreeCAD document."""

from contextlib import contextmanager
import importlib.util
import os
from pathlib import Path
import sys

import FreeCAD as App

RACK_SOURCE = Path(__file__).resolve().parents[2] / "modular_shoe_rack" / "src"
RACK_MODULES = ("parameters", "validate", "floor_checks", "components", "components.floor",
                "components.frame", "components.rail")


@contextmanager
def rack_builders():
    """Isolate the rack's top-level imports and suppress its console entry."""
    originals = {name: sys.modules.pop(name) for name in RACK_MODULES if name in sys.modules}
    import_path = sys.path[:]
    stage = os.environ.pop("RACK_STAGE", None)
    try:
        spec = importlib.util.spec_from_file_location("_rack_mating_reference",
                                                      RACK_SOURCE / "main.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.path[:] = import_path
        for name in RACK_MODULES:
            sys.modules.pop(name, None)
        sys.modules.update(originals)
        if stage is not None:
            os.environ["RACK_STAGE"] = stage


@contextmanager
def rack_document(width):
    """Provide reference dimensions and native geometry without saving either."""
    with rack_builders() as rack:
        dimensions = rack.p.Dimensions(shoe=width)
        doc = rack.assembly(dimensions)
        try:
            yield dimensions, doc
        finally:
            App.closeDocument(doc.Name)
