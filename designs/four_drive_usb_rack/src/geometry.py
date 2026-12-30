"""Common inspection primitives. Shapes are in rack or shelf coordinates, in mm."""
import FreeCAD as App
import Part
import parameters as p

V = App.Vector


def require(condition, message):
    if not condition:
        raise ValueError(message)


def near(actual, expected, label, tol=p.DIM):
    require(abs(actual-expected) <= tol, f"{label}: {actual} vs {expected}")
    return actual


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))


def move(shape, dx=0, dy=0, dz=0):
    result = shape.copy()
    result.translate(V(dx, dy, dz))
    return result


def bounds(shape):
    b = shape.optimalBoundingBox(False, False)
    return (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)


def common(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.
    return sum(s.Volume for s in a.common(b).Solids)


def clear(a, b, label):
    v = common(a, b)
    require(0 <= v <= p.NOISE, f"{label}: interference {v} mm³")
    return v


def filled(shape, probe, label):
    return near(common(shape, probe), probe.Volume, label, p.NOISE)


def blocked(a, b, label):
    v = common(a, b)
    require(v > p.NOISE, f"{label}: no positive engagement")
    return v


def sweep_clear(shape, delta, obstacle, label):
    """Cover the initial solid and all advancing planar faces over straight travel."""
    direction = V(*delta)
    clear(shape, obstacle, label)
    clear(move(shape, *delta), obstacle, label)
    for face in shape.Faces:
        if isinstance(face.Surface, Part.Plane):
            if face.normalAt(0, 0).dot(direction) > 1e-8:
                clear(face.extrude(direction), obstacle, label)
        else:
            # Only axial motion keeps the curved surface within the end-face sweep.
            require(isinstance(face.Surface, Part.Cylinder) and
                    face.Surface.Axis.cross(direction).Length < 1e-8,
                    f"{label}: use an enclosing prism for a curved sweep")
    return list(delta)


def drives(z=0, dx=0, dy=0):
    """Four long-edge seats at a common horizontal offset from center."""
    require(abs(dx) <= p.PLAY_X and abs(dy) <= p.PLAY_Y, "Drive outside bay play")
    return [box(x+p.PLAY_X+dx, p.FRONT+p.PLAY_Y+dy, z+p.BASE, *p.DRIVE)
            for x in p.BAYS]
