"""Named native profiles and features in the body's local coordinate system."""

import FreeCAD as App
import Part
import Sketcher


def datum(plane, offset):
    """Place an XY, YZ or XZ sketch at the missing coordinate."""
    x = App.Vector(1, 0, 0)
    y = App.Vector(0, 1, 0)
    z = App.Vector(0, 0, 1)
    u, v, normal, origin = {
        "XY": (x, y, z, App.Vector(0, 0, offset)),
        "YZ": (y, z, x, App.Vector(offset, 0, 0)),
        "XZ": (x, z, -y, App.Vector(0, offset, 0)),
    }[plane]
    return App.Placement(origin, App.Rotation(u, v, normal, "ZXY"))


def _vector(point):
    return App.Vector(*point, 0)


def _line(start, end):
    return Part.LineSegment(_vector(start), _vector(end)), start, 1, 2, None


def _arc(start, middle, end):
    first, through, last = map(_vector, (start, middle, end))
    first_chord = through - first
    second_chord = last - through
    span = last - first
    cross = first_chord.cross(span).z
    if cross == 0:
        raise ValueError("An arc requires three noncollinear profile points")
    radius = first_chord.Length * second_chord.Length * span.Length / (2 * abs(cross))
    if cross > 0:
        return Part.Arc(first, through, last), start, 1, 2, radius
    # Sketcher uses counterclockwise arcs. Remember the loop's endpoint order.
    return Part.Arc(last, through, first), start, 2, 1, radius


def _edges(points):
    start, *rest = points
    previous = start
    for point in rest:
        if len(point) == 4:
            middle, end = point[:2], point[2:]
            yield _arc(previous, middle, end)
        else:
            end = point
            yield _line(previous, end)
        previous = end
    if previous != start:
        yield _line(previous, start)


def _dimension(sketch, label, constraint, equivalent=None):
    index = sketch.addConstraint(constraint)
    sketch.renameConstraint(index, label)
    if equivalent is not None:
        sketch.setExpression(f"Constraints.{label}", f"Constraints.{equivalent}")


def _profile(body, name, plane, offset, points):
    edges = list(_edges(points))
    sketch = body.newObject("Sketcher::SketchObject", name + "Profile")
    sketch.Placement = datum(plane, offset)
    sketch.addGeometry([geometry for geometry, *_ in edges], False)
    coordinates = {}
    radii = {}
    for index, (_, point, start, end, radius) in enumerate(edges):
        following = (index + 1) % len(edges)
        sketch.addConstraint(Sketcher.Constraint(
            "Coincident", index, end, following, edges[following][2]
        ))
        for axis, value, reference in zip(("X", "Y"), point, (-2, -1)):
            if abs(value) < 1e-12:
                sketch.addConstraint(Sketcher.Constraint("PointOnObject", index, start, reference))
                continue
            label = f"Point{index + 1}{axis}"
            equivalent = coordinates.setdefault((axis, value), label)
            constraint = Sketcher.Constraint("Distance" + axis, index, start, value)
            _dimension(sketch, label, constraint, equivalent if equivalent != label else None)
        if radius is not None:
            label = f"RootRadius{index + 1}"
            equivalent = radii.setdefault(radius, label)
            constraint = Sketcher.Constraint("Radius", index, radius)
            _dimension(sketch, label, constraint, equivalent if equivalent != label else None)
    return sketch


def _feature(body, name, plane, offset, points, length, *, cut):
    document = body.Document
    previous = body.Tip
    sketch = _profile(body, name, plane, offset, points)
    document.recompute()
    kind = "PartDesign::Pocket" if cut else "PartDesign::Pad"
    feature = body.newObject(kind, name)
    feature.Profile = sketch
    feature.Length = length
    feature.Reversed = cut != (plane == "XZ")
    document.recompute()
    sketch.Visibility = False
    if previous is not None:
        previous.Visibility = False
    feature.Visibility = True
    return feature


def pad(body, name, plane, offset, points, length):
    """Pad a closed loop along positive Z (XY), X (YZ), or Y (XZ).

    Supply the initial (u, v) point followed by line endpoints and any
    (mid_u, mid_v, end_u, end_v) arc descriptors. A final line closes the loop
    if its current endpoint differs from the initial point.
    """
    return _feature(body, name, plane, offset, points, length, cut=False)


def pocket(body, name, plane, offset, points, length):
    """Cut a closed loop in the same positive direction as pad."""
    return _feature(body, name, plane, offset, points, length, cut=True)


def _rectangle(x, y, dx, dy):
    return ((x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy))


def box(body, name, x, y, z, dx, dy, dz):
    """Pad a rectangular volume from its minimum corner."""
    return pad(body, name, "XY", z, _rectangle(x, y, dx, dy), dz)


def cut_box(body, name, x, y, z, dx, dy, dz):
    """Pocket a rectangular volume from its minimum corner."""
    return pocket(body, name, "XY", z, _rectangle(x, y, dx, dy), dz)
