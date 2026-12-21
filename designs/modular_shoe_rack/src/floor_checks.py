"""Inspect the installed honeycomb floor and flat reference soles in FreeCAD."""

from itertools import combinations, product
from math import hypot, sqrt

import parameters as p
from components.floor import cells, hexagon


GEOMETRY_TOL = 1e-5


def _plane_faces(shape, axis, plane):
    faces = []
    for face in shape.Faces:
        bounds = face.BoundBox
        if all(abs(getattr(bounds, axis + limit) - plane) < GEOMETRY_TOL
               for limit in ("Min", "Max")):
            faces.append(face)
    return faces


def _xy_bounds(points):
    xs, ys = zip(*points)
    return min(xs), max(xs), min(ys), max(ys)


def _rectangle(bounds):
    x0, x1, y0, y1 = bounds
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _vertices(wire):
    return [(vertex.Point.x, vertex.Point.y) for vertex in wire.OrderedVertexes]


def _edges(points):
    return zip(points, points[1:] + points[:1])


def _edge_key(points):
    return tuple(sorted(tuple(round(value, 6) for value in point) for point in points))


def _gap(point, edge):
    x, y = point
    (a, b), (c, e) = edge
    dx, dy = c - a, e - b
    fraction = min(1, max(0, ((x - a)*dx + (y - b)*dy) / (dx*dx + dy*dy)))
    return hypot(x - a - fraction*dx, y - b - fraction*dy)


def _clipped_area(points, bounds):
    polygon = points
    for axis, limit, sense in ((0, bounds[0], 1), (0, bounds[1], -1),
                               (1, bounds[2], 1), (1, bounds[3], -1)):
        clipped = []
        for start, end in _edges(polygon):
            first = (start[axis] - limit) * sense
            last = (end[axis] - limit) * sense
            if first >= 0:
                clipped.append(start)
            if (first < 0) != (last < 0):
                fraction = first / (first - last)
                clipped.append(tuple(a + (b - a) * fraction for a, b in zip(start, end)))
        polygon = clipped
    return abs(sum(a*e - b*c for (a, b), (c, e) in _edges(polygon))) / 2


def _geometry(d, panel):
    from validate import near, near_values, require

    right = d.width - d.side - d.grid_clearance
    outline = (right - d.panel_width, right, 0, d.depth)
    faces = _plane_faces(panel, "Z", d.sole)
    require(len(panel.Solids) == 1 and len(faces) == 1, "Floor top must be one planar face of one solid")
    top = faces[0]
    outer = _vertices(top.OuterWire)
    require(len(outer) == 4 and len(top.OuterWire.Edges) == 4, "Floor perimeter must be rectangular")
    for actual, expected in zip(sorted(outer), sorted(_rectangle(outline))):
        near_values(actual, expected, "Floor outer corner", GEOMETRY_TOL)

    def loop_order(points):
        x0, x1, y0, y1 = _xy_bounds(points)
        return round(y0 + y1, 5), x0 + x1

    holes = sorted((_vertices(wire) for wire in top.Wires if not wire.isSame(top.OuterWire)),
                   key=loop_order)
    expected_holes = sorted(([(right - x, y) for x, y in hexagon(d, point)]
                             for field in cells(d) for point in field), key=loop_order)
    require(len(holes) == len(expected_holes) == 132, "Floor must contain 132 complete apertures")
    opening_edges = set()
    flats = []
    for actual, expected in zip(holes, expected_holes):
        require(len(actual) == 6, "A floor aperture is not a hexagon")
        for vertex, target in zip(sorted(actual, key=lambda pt: (round(pt[0], 5), pt[1])),
                                  sorted(expected, key=lambda pt: (round(pt[0], 5), pt[1]))):
            near_values(vertex, target, "Hex aperture vertex", GEOMETRY_TOL)
        x0, x1, y0, y1 = _xy_bounds(actual)
        near(x1-x0, d.hex_flats, "Hex aperture across flats", GEOMETRY_TOL)
        near(y1-y0, 2*d.hex_flats/sqrt(3), "Hex aperture across corners", GEOMETRY_TOL)
        flats.append(x1-x0)
        for edge in _edges(actual):
            (x0, y0), (x1, y1) = edge
            near(hypot(x1-x0, y1-y0), d.hex_flats/sqrt(3), "Hex side length", GEOMETRY_TOL)
            opening_edges.add(_edge_key(edge))

    actual_walls = set()
    for face in panel.Faces:
        bounds = face.BoundBox
        if (abs(bounds.ZMin - d.rail_top) < GEOMETRY_TOL
                and abs(bounds.ZMax - d.sole) < GEOMETRY_TOL):
            edge = [(v.Point.x, v.Point.y) for v in face.Vertexes
                    if abs(v.Point.z - d.sole) < GEOMETRY_TOL]
            if len(edge) == 2 and len(face.Edges) == 4:
                expected_area = hypot(edge[0][0] - edge[1][0], edge[0][1] - edge[1][1]) * d.grid_thickness
                near(face.Area, expected_area, "Full-height floor wall area", GEOMETRY_TOL)
                actual_walls.add(_edge_key(edge))
    require(opening_edges <= actual_walls, "Apertures must have through walls from floor top to underside")

    envelope = [_xy_bounds(hole) for hole in holes]
    border = min(min(b[0] - outline[0], outline[1] - b[1], b[2], d.depth - b[3]) for b in envelope)
    require(border >= d.grid_border - GEOMETRY_TOL, "Floor aperture interrupts the solid border")
    bands = [(seat - d.bearing_depth / 2, seat + d.bearing_depth / 2) for seat in d.seats]
    for low, high in bands:
        require(all(y1 <= low + GEOMETRY_TOL or y0 >= high - GEOMETRY_TOL
                    for _, _, y0, y1 in envelope), "A floor aperture interrupts a rail bearing band")

    web = float("inf")
    for i, j in combinations(range(len(holes)), 2):
        ax0, ax1, ay0, ay1 = envelope[i]
        bx0, bx1, by0, by1 = envelope[j]
        if hypot(max(ax0 - bx1, bx0 - ax1, 0), max(ay0 - by1, by0 - ay1, 0)) > d.web + 1:
            continue
        for a, b in ((holes[i], holes[j]), (holes[j], holes[i])):
            web = min(web, min(_gap(point, edge) for point in a for edge in _edges(b)))
    require(d.web - GEOMETRY_TOL <= web < float("inf"), "Floor web is thinner than the selected section")

    rib_bottom = d.rail_top - d.rib_height
    rib_faces = sorted(_plane_faces(panel, "Z", rib_bottom), key=lambda face: face.BoundBox.XMin)
    require(len(rib_faces) == len(d.rib_centers), "Floor must have five distinct rib bottoms")
    rib_bounds = []
    for face, center in zip(rib_faces, reversed(d.rib_centers)):
        center = right - center
        x0, x1 = center - d.rib_width / 2, center + d.rib_width / 2
        run = (x0, x1, *d.rib_run)
        bounds = face.BoundBox
        near_values((bounds.XMin, bounds.XMax, bounds.YMin, bounds.YMax), run,
                    "Floor rib bottom extent", GEOMETRY_TOL)
        near(face.Area, d.rib_width*(run[3] - run[2]), "Continuous floor rib bottom area", GEOMETRY_TOL)
        require(all(hole_x1 <= x0 + GEOMETRY_TOL or hole_x0 >= x1 - GEOMETRY_TOL
                    for hole_x0, hole_x1, _, _ in envelope), "Floor aperture cuts a rib track")
        rib_bounds.append(run)
    for x0, x1, y0, y1 in rib_bounds:
        for axis, plane, area in (("X", x0, (y1-y0)*d.rib_height),
                                  ("X", x1, (y1-y0)*d.rib_height),
                                  ("Y", y0, (x1-x0)*d.rib_height),
                                  ("Y", y1, (x1-x0)*d.rib_height)):
            walls = [face for face in _plane_faces(panel, axis, plane)
                     if abs(face.BoundBox.ZMin - rib_bottom) < GEOMETRY_TOL
                     and abs(face.BoundBox.ZMax - d.rail_top) < GEOMETRY_TOL
                     and face.BoundBox.XMin >= x0 - GEOMETRY_TOL
                     and face.BoundBox.XMax <= x1 + GEOMETRY_TOL]
            near(sum(face.Area for face in walls), area, "Continuous rib wall to root", GEOMETRY_TOL)
    rib_volume = len(rib_bounds) * d.rib_width * (d.rib_run[1] - d.rib_run[0]) * d.rib_height
    near(panel.Volume, top.Area * d.grid_thickness + rib_volume, "Continuous panel and ribs volume", GEOMETRY_TOL)
    return outline, holes, rib_bounds, bands, {
        "apertures": len(holes), "across_flats_mm": [min(flats), max(flats)], "minimum_web_mm": web,
        "minimum_border_mm": border, "rib_bounds_mm": rib_bounds, "rib_join_area_mm2": rib_volume / d.rib_height,
        "bearing_bands_y_mm": bands, "top_solid_area_mm2": top.Area,
        "sheet_volume_cm3": d.panel_width * d.depth * d.grid_thickness / 1000,
    }


def _registration(d, frames, rails, outline, ribs, bands):
    from validate import bearing, box, clear_of, near, require

    x0, x1, y0, y1 = outline
    rib_bottom = d.rail_top - d.rib_height
    obstacles = (*frames, *rails)
    clear_height = max(shape.BoundBox.ZMax for shape in obstacles) + 1
    front_limit = rails[0].BoundBox.YMax
    rear_limit = rails[1].BoundBox.YMin
    left_limit = frames[0].BoundBox.XMax
    right_limit = frames[1].BoundBox.XMin
    evidence = []

    def contact(a, b, axis, plane):
        return sum(first.common(second).Area for first in _plane_faces(a, axis, plane)
                   for second in _plane_faces(b, axis, plane))

    for dx, dy in product((-d.grid_clearance, 0, d.grid_clearance),
                          (-d.rib_end_clearance, 0, d.rib_end_clearance)):
        # Sweeping the plate's complete rectangular envelope also covers
        # its perforated solid. The five individual rib sweeps are exact.
        panel_sweep = box(x0+dx, y0+dy, d.rail_top, x1-x0, y1-y0, clear_height-d.rail_top)
        for shape in obstacles:
            clear_of(panel_sweep, shape, "vertical floor placement and removal")
        panel_slab = box(x0+dx, y0+dy, d.rail_top, x1-x0, y1-y0, d.grid_thickness)
        gaps = [x0+dx-left_limit, right_limit-x1-dx,
                ribs[0][2]+dy-front_limit, rear_limit-ribs[0][3]-dy]
        targets = [d.grid_clearance+dx, d.grid_clearance-dx,
                   d.rib_end_clearance+dy, d.rib_end_clearance-dy]
        for gap, target in zip(gaps, targets):
            near(gap, target, "Floor travel gap", GEOMETRY_TOL)
        side_contact = [contact(panel_slab, frame, "X", limit) for frame, limit in
                        zip(frames, (left_limit, right_limit))]
        end_contact = [0.0, 0.0]
        for u0, u1, v0, v1 in ribs:
            rib_sweep = box(u0+dx, v0+dy, rib_bottom, u1-u0, v1-v0, clear_height-rib_bottom)
            for shape in obstacles:
                clear_of(rib_sweep, shape, "vertical rib placement and removal")
            rib = box(u0+dx, v0+dy, rib_bottom, u1-u0, v1-v0, d.rib_height)
            for index, (rail, limit) in enumerate(zip(rails, (front_limit, rear_limit))):
                end_contact[index] += contact(rib, rail, "Y", limit)
        for gap, area in zip(targets, side_contact + end_contact):
            require((area > GEOMETRY_TOL) == (abs(gap) < GEOMETRY_TOL),
                    "Floor stop must bear only at its matching travel limit")
        patches = []
        span = min(x1+dx, d.width-d.inset) - max(x0+dx, d.inset)
        for rail, (low, high) in zip(rails, bands):
            gauge = box(x0+dx, low+dy, d.rail_top, x1-x0, high-low, d.grid_thickness)
            area = sum(face.Area for face in bearing(rail, gauge, d.rail_top))
            require(span > 0 and area >= span*d.bearing_depth - GEOMETRY_TOL,
                    "Floor bearing band lost contact along the full-width rail span")
            patches.append(area)
        shifted_depth = max(d.depth, y1+dy) - min(0, y0+dy)
        require(max(d.width, shifted_depth) <= p.BED, "Shifted rack exceeds the footprint limit")
        evidence.append({"offset_mm": [dx, dy], "gaps_mm": gaps, "side_stop_mm2": side_contact,
                         "rail_stop_mm2": end_contact, "bearing_mm2": patches,
                         "rack_xy_mm": [d.width, shifted_depth]})
    return evidence


def _footwear(d, shapes, outline, holes, bands, rails):
    from validate import box, clear_of, margin, moved, near, require

    upper = [moved(shape, z=d.pitch) for shape in shapes]
    opening = min(rail.BoundBox.ZMin for rail in rails) + d.pitch - d.sole
    near(opening, 147, "Upper rail opening", GEOMETRY_TOL)
    left = d.side + d.margin + d.shoe / 2
    lane_centers = [left, d.width - left]
    center_y = d.depth / 2
    zones = (bands[0], (center_y-d.bearing_depth/2, center_y+d.bearing_depth/2), bands[1])
    evidence = {}
    for name, length, width, height in d.footwear:
        start = (d.depth - length) / 2
        stop = start + length
        headroom = opening - height
        near(-start, 45 if name == "shoe" else 30, f"{name} overhang", GEOMETRY_TOL)
        near(headroom, 12 if name == "shoe" else 57, f"{name} headroom", GEOMETRY_TOL)
        pair, sweeps, contacts = [], [], []
        for index, center_x in enumerate(lane_centers):
            u0, u1 = center_x - width/2, center_x + width/2
            pair.append(box(u0, start, d.sole, width, length, height))
            sweeps.append(box(u0, -length, d.sole, width, stop+length, height))
            x0, x1 = max(u0, outline[0]), min(u1, outline[1])
            y0, y1 = max(start, outline[2]), min(stop, outline[3])
            require(x1 > x0 and y1 > y0, f"{name} lane {index+1} has no projected support")

            def contact(low, high):
                area = (x1-x0)*(high-low)
                return area - sum(_clipped_area(hole, (x0, x1, low, high)) for hole in holes)

            areas = [contact(max(y0, low), min(y1, high)) for low, high in zones]
            require(min(areas) > 0, f"{name} lane {index+1} lacks distributed contact")
            # Both solid end strips reach every corner, so the support hull
            # is the intersection rectangle even where its interior has holes.
            require(y0 == outline[2] and y1 == outline[3], f"{name} misses a solid end strip")
            polygon = _rectangle((x0, x1, y0, y1))
            contacts.append({"total_mm2": contact(y0, y1), "zones_mm2": areas,
                             "polygon_mm": polygon, "center_margin_mm": margin(polygon, center_x, center_y)})
        for index, sweep in enumerate(sweeps):
            clear_of(sweep, pair[1-index], f"single {name} with neighboring sole")
            for shape in (*shapes, *upper):
                clear_of(sweep, shape, f"{name} horizontal insertion and withdrawal")
        clear_of(*sweeps, f"paired {name} insertion and withdrawal")
        evidence[name] = {"contacts": contacts, "overhang_mm": -start, "opening_mm": opening,
                          "upper_clearance_mm": headroom, "y_sweep_mm": [-length, stop],
                          "paths": ["single left", "single right", "paired", "reverse of each"]}
    return evidence


def inspect_floor(d, shapes):
    """Return measured aperture, engagement and footwear evidence."""
    frames = [shapes[p.BODIES.index(name)] for name in p.FRAMES]
    rails = [shapes[p.BODIES.index(name)] for name in p.RAILS]
    panel = shapes[p.BODIES.index(p.FLOOR)]
    outline, holes, ribs, bands, geometry = _geometry(d, panel)
    return {"geometry": geometry, "registration": _registration(d, frames, rails, outline, ribs, bands),
            "footwear": _footwear(d, shapes, outline, holes, bands, rails)}
