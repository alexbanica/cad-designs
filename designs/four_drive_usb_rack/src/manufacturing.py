"""Print orientations and measured bed-contact sections, independent of slicer settings."""
import math

import FreeCAD as App
import Mesh
import MeshPart
import Part

from geometry import V, bounds, box, move, near, require
import parameters as p


def bed_pose(shape, normal):
    part = shape.copy()
    rotation = App.Rotation(V(*normal), V(0, 0, -1))
    part.Placement = App.Placement(V(), rotation).multiply(part.Placement)
    return move(part, *(-v for v in bounds(part)[:3]))


def support(points, center):
    """Convex hull of one initial island, and signed minimum edge distance."""
    def cross(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])

    def chain(vertices):
        result = []
        for v in vertices:
            while len(result) > 1 and cross(result[-2], result[-1], v) <= 0:
                result.pop()
            result.append(v)
        return result[:-1]

    vertices = sorted(set(points))
    hull = chain(vertices) + chain(reversed(vertices))
    require(len(hull) >= 3, "degenerate first contact")
    margin = min(cross(a, b, center)/math.dist(a, b)
                 for a, b in zip(hull, hull[1:] + hull[:1]))
    return hull, margin


def narrow_sections(face):
    """Minimum filled chord through each interval between projected corner coordinates."""
    rings = [[(v.Point.x, v.Point.y) for v in wire.OrderedVertexes] for wire in face.Wires]
    widths = []
    for axis in (0, 1):
        levels = sorted({round(v[axis], 7) for ring in rings for v in ring})
        for lo, hi in zip(levels, levels[1:]):
            at = (lo+hi)/2
            hits = []
            for ring in rings:
                for a, b in zip(ring, ring[1:]+ring[:1]):
                    if (a[axis] < at) != (b[axis] < at):
                        t = (at-a[axis])/(b[axis]-a[axis])
                        hits.append(a[1-axis] + t*(b[1-axis]-a[1-axis]))
            hits.sort()
            widths.extend(end-start for start, end in zip(hits[::2], hits[1::2]))
    # For sloping dovetail flanks the narrowest wall can be at an endpoint.
    return min(widths), rings


def contact(shape, name):
    """Follow partial solids back to their own bed regions, including early unions."""
    top = bounds(shape)[5]
    plane = Part.makePlane(p.PLATE+2, p.PLATE+2, V(-1, -1, 0))
    faces = shape.common(plane).removeSplitter().Faces
    require(faces and (name != "Rack" or len(faces) == 1), f"{name} bed contact")
    islands = []
    for face in faces:
        neck, outline = narrow_sections(face)
        islands.append(dict(area=face.Area, outline=outline, min_mid_interval_chord=neck,
                            spans=[bounds(face)[i+3]-bounds(face)[i] for i in (0, 1)], holes=len(face.Wires)-1))
    levels = {.2, .4, 1.}
    if len(faces) > 1:
        levels.update(v.Point.z + delta for v in shape.Vertexes for delta in (-.01, .01)
                      if 0 < v.Point.z + delta <= top)
    growth = []
    for z in sorted(set(round(h, 6) for h in levels)):
        slab = shape.common(box(-1, -1, -1, p.PLATE+2, p.PLATE+2, z+1))
        sections = []
        for solid in slab.Solids:
            ids = [i for i, face in enumerate(faces) if solid.common(face).Area > p.NOISE]
            require(ids, f"{name}: isolated unsupported start at {z}")
            c = solid.CenterOfMass
            hull, margin = support([(v.Point.x, v.Point.y) for i in ids for v in faces[i].Vertexes],
                                   (c.x, c.y))
            require(margin > 0, f"{name}: unstable island {ids} at {z}")
            sections.append(dict(islands=ids, support=hull, margin=margin,
                                 projected_center=[c.x, c.y], volume=solid.Volume,
                                 top_area=solid.common(move(plane, dz=z)).Area))
        growth.append(dict(z=z, sections=sections))
        if z >= 1 and len(sections) == 1:
            break
    if name == "Rack":
        near(faces[0].Area, p.W*p.D, "continuous bed area")
    return dict(islands=islands, growth=growth)


def stl(shape, name, path):
    posed = bed_pose(shape, p.BED[name])
    extents = bounds(posed)
    require(max(extents[3:]) <= p.PLATE, f"{name}: oversized CAD plate")
    mesh = MeshPart.meshFromShape(Shape=posed, LinearDeflection=p.MESH_DEFLECTION,
                                  AngularDeflection=.15, Relative=False)
    mesh.write(str(path))
    check = Mesh.Mesh(str(path))
    b = check.BoundBox
    actual = (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)
    for result, target in zip(actual, extents):
        near(result, target, name+" STL bounds", p.MESH_BOUND)
    near(b.ZMin, 0, name+" bed", 1e-6)
    require(max(actual[3:]) <= p.PLATE and check.isSolid() and check.countComponents() == 1
            and not check.hasNonManifolds() and not check.hasNonUniformOrientedFacets()
            and not check.hasSelfIntersections(), f"{name} invalid STL")
    near(check.Volume, shape.Volume, name+" STL volume", p.MESH_REL*shape.Volume)
    # Native vertex checks include small locks, grooves and hook corners.
    points = check.Topology[0]
    max_error = max(min((v.Point-pt).Length for pt in points) for v in posed.Vertexes)
    require(max_error <= p.MESH_BOUND, f"{name} lost corner {max_error}")
    return dict(normal=p.BED[name], bounds=actual, volume=check.Volume, facets=check.CountFacets,
                corner_error=max_error, contact=contact(posed, name))
