"""Constrained polygon profiles for native accessory features."""

import FreeCAD as App
import Part
import Sketcher


def add_profile(body, name, loops, length, placement, *, pocket=False, expressions=None):
    """Add a pad or pocket from named vertex dimensions in a local plane."""
    doc = body.Document
    expressions = expressions or {}
    sketch = body.newObject("Sketcher::SketchObject", name + "Profile")
    sketch.Placement = placement
    for loop in loops:
        start = sketch.GeometryCount
        for index, (x, y) in enumerate(loop):
            next_x, next_y = loop[(index + 1) % len(loop)]
            sketch.addGeometry(Part.LineSegment(App.Vector(x, y, 0),
                                                App.Vector(next_x, next_y, 0)), False)
        for index, (x, y) in enumerate(loop):
            edge = start + index
            next_edge = start + (index + 1) % len(loop)
            sketch.addConstraint(Sketcher.Constraint("Coincident", edge, 2, next_edge, 1))
            for axis, value in (("X", x), ("Y", y)):
                if abs(value) < 1e-12:
                    axis_constraint = "PointOnObject"
                    sketch.addConstraint(Sketcher.Constraint(
                        axis_constraint, edge, 1, -2 if axis == "X" else -1
                    ))
                else:
                    label = f"{axis}{edge + 1}"
                    constraint = sketch.addConstraint(
                        Sketcher.Constraint("Distance" + axis, edge, 1, value)
                    )
                    sketch.renameConstraint(constraint, label)
                    if label in expressions:
                        sketch.setExpression("Constraints." + label, expressions[label])
    doc.recompute()
    feature = body.newObject("PartDesign::Pocket" if pocket else "PartDesign::Pad", name)
    feature.Profile = sketch
    feature.Length = length
    feature.Reversed = pocket
    doc.recompute()
    for item in body.Group:
        item.Visibility = item == feature
    return feature
