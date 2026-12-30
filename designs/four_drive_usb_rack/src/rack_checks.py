"""Inspect native rack material and continuous drive and USB paths."""
from itertools import combinations, product

import Part

import parameters as p
from components.rack import end_starts
from geometry import V, blocked, bounds, box, clear, drives, filled, move, near, require


def _check_rack(rack, guide_height):
    top = p.BASE + guide_height
    measured = [near(value, expected, f"Rack bound {axis}") for axis, (value, expected)
                in enumerate(zip(bounds(rack), (0., 0., 0., p.W, p.D, top), strict=True))]
    floor = box(0, 0, 0, p.W, p.D, p.BASE)
    expected_volume = filled(rack, floor, "Uninterrupted base")
    guide_open_span = p.DEPTH - 2 * p.GUIDE
    guides = []
    for index, (x, width) in enumerate(p.GUIDES, start=1):
        for end, y in (("Front", p.FRONT), ("Rear", p.REAR - p.GUIDE)):
            guide = box(x, y, p.BASE, width, p.GUIDE, guide_height)
            expected_volume += filled(rack, guide, f"{end} guide {index}")
            guides.append(dict(end=end, bounds_mm=list(bounds(guide))))
        clear(rack, box(x, p.FRONT + p.GUIDE, p.BASE, width, guide_open_span,
                        guide_height), f"Open guide span {index}")

    apertures = []
    for index, x in enumerate(p.BAYS, start=1):
        clear(rack, box(x, p.FRONT, p.BASE, p.BAY, p.DEPTH, guide_height),
              f"Unobstructed bay {index}")
        for end, y in end_starts():
            stop_xs = (x, x + p.BAY - p.STOP)
            stops = []
            for side, stop_x in zip(("Left", "Right"), stop_xs, strict=True):
                stop = box(stop_x, y, p.BASE, p.STOP, p.STOP, p.STOP)
                expected_volume += filled(rack, stop, f"{end} stop {index} {side}")
                root_x = x - p.STOP_ROOT if side == "Left" else x + p.BAY
                root = box(root_x, y, p.BASE, p.STOP_ROOT, p.STOP, p.STOP)
                expected_volume += filled(rack, root, f"{end} stop root {index} {side}")
                stops.append(list(bounds(stop)))
            low = box(x + p.STOP, y, p.BASE, p.BAY - 2 * p.STOP, p.STOP, p.STOP)
            high = box(x, y, p.BASE + p.STOP, p.BAY, p.STOP, guide_height - p.STOP)
            clear(rack, low, f"{end} low opening {index}")
            clear(rack, high, f"{end} upper opening {index}")
            apertures.append(dict(bay=index, end=end, stop_bounds_mm=stops,
                                  low_opening_mm=p.BAY - 2 * p.STOP,
                                  upper_opening_mm=p.BAY))
    near(rack.Volume, expected_volume, "Rack contains only floor, guides, roots and stops", p.NOISE)

    return dict(bounds_mm=measured, floor_mm=[p.W, p.D, p.BASE],
                bed_contact_mm2=p.W * p.D, guide_height_mm=guide_height, guides=guides,
                guide_open_span_mm=guide_open_span, end_apertures=apertures,
                bay_opening_mm=[p.BAY, p.DEPTH], bay_pitch_mm=p.PITCH,
                exposed_drive_height_mm=p.DRIVE[2] - guide_height,
                centered_drive_clearance_mm=[p.PLAY_X, p.PLAY_Y],
                centered_drive_gap_mm=p.PITCH - p.DRIVE[0])


def _stop_face(x, y, z, width):
    points = [V(x, y, z), V(x + width, y, z),
              V(x + width, y, z + p.STOP), V(x, y, z + p.STOP)]
    return Part.Face(Part.makePolygon([*points, points[0]]))


def _stop_contacts(rack, index, left, rise, drive):
    z = p.BASE + rise
    nominal_x = left + p.PLAY_X
    contacts = []
    for end, start_y in end_starts():
        direction = -1 if end == "Front" else 1
        face_y = p.FRONT if end == "Front" else p.REAR
        stops = [box(x, start_y, z, p.STOP, p.STOP, p.STOP)
                 for x in (left, left + p.BAY - p.STOP)]
        extremes = []
        for dx in (-p.PLAY_X, p.PLAY_X):
            seated = move(drive, dx=dx, dy=direction * p.PLAY_Y)
            clear(seated, rack, f"Bay {index} seated at {end} stop pair")
            beyond = move(seated, dy=direction * p.DIM)
            areas, obstructions = [], []
            for stop in stops:
                stop_x = bounds(stop)[0]
                overlap_start = max(stop_x, nominal_x + dx)
                overlap_end = min(stop_x + p.STOP, nominal_x + dx + p.DRIVE[0])
                width = overlap_end - overlap_start
                require(width > 0, f"Bay {index} misses a {end} stop")
                contact = _stop_face(overlap_start, face_y, z, width)
                areas.append(near(rack.common(contact).Area, contact.Area,
                                  f"Bay {index} actual {end} contact area", p.NOISE))
                # The native rack check established this entire stop solid as material.
                obstructions.append(blocked(stop, beyond, f"Bay {index} {end} stop"))
            extremes.append(dict(x_offset_mm=dx, contact_areas_mm2=areas,
                                 overtravel_intersections_mm3=obstructions))
        # Each translation's contact width is the overlap of two intervals.
        # Its minimum over the play interval occurs at one of the checked ends.
        contacts.append(dict(end=end, y_offset_mm=direction * p.PLAY_Y,
                             overtravel_mm=p.DIM, x_extremes=extremes,
                             minimum_contact_areas_mm2=[min(a, b) for a, b in zip(
                                 *(entry["contact_areas_mm2"] for entry in extremes), strict=True)]))
    return contacts


def _drive_paths(rack, hardware, device_envelopes, rise):
    start_z = rise + p.BASE
    drive_top = start_z + p.DRIVE[2]
    paths = []
    for index, (left, drive) in enumerate(zip(p.BAYS, drives(rise), strict=True), start=1):
        fixed = {**hardware, **{name: solid for name, solid in device_envelopes.items()
                               if name != index}}
        travel = max(drive_top, *(bounds(solid)[5] for solid in fixed.values())) - start_z + p.DIM
        # Both path directions through every allowed X/Y translation occupy one prism.
        sweep = box(left, p.FRONT, start_z, p.BAY, p.DEPTH, p.DRIVE[2] + travel)
        for name, solid in fixed.items():
            clear(sweep, solid, f"Bay {index} lift and reverse insertion vs {name}")
        # A contacting face over the entire play union supports every translated edge.
        footprint = Part.makePlane(p.BAY, p.DEPTH, V(left, p.FRONT, start_z))
        coverage = near(rack.common(footprint).Area, p.BAY * p.DEPTH,
                        f"Bay {index} actual floor support through full play", p.NOISE)
        paths.append(dict(bay=index, drive_bounds_mm=list(bounds(drive)),
                          support_area_through_play_mm2=coverage,
                          floor_contact_mm2=p.DRIVE[0] * p.DRIVE[1],
                          upward_travel_mm=travel, swept_bounds_mm=list(bounds(sweep)),
                          stop_contacts=_stop_contacts(rack, index, left, rise, drive)))
    return paths


def _plug_approaches(hardware, device_envelopes, rise):
    approaches, envelopes = [], {}
    width, height = p.PLUG
    z = rise + p.BASE + (p.DRIVE[2] - height) / 2
    for index, left in enumerate(p.BAYS, start=1):
        x = left + (p.BAY - width) / 2 - p.PLAY_X
        for end, y in (("Front", p.FRONT - p.APPROACH),
                       ("Rear", p.REAR - 2 * p.PLAY_Y)):
            # An envelope is the exact union of translated plug prisms at this end.
            prism = box(x, y, z, width + 2 * p.PLAY_X, p.APPROACH + 2 * p.PLAY_Y, height)
            for name, solid in hardware.items():
                clear(prism, solid, f"Bay {index} {end} plug vs {name}")
            for neighbor, solid in device_envelopes.items():
                if neighbor != index:
                    clear(prism, solid, f"Bay {index} {end} plug vs drive {neighbor}")
            approaches.append(dict(bay=index, end=end, swept_bounds_mm=list(bounds(prism))))
            envelopes[index, end] = prism

    compatible = []
    for (first, a), (second, b) in combinations(envelopes.items(), 2):
        if first[0] != second[0]:
            clear(a, b, f"Simultaneous plugs {first} and {second}")
            compatible.append((first, second))
    return dict(assumed_plug_mm=[width, height], outward_approach_mm=p.APPROACH,
                drive_play_mm=[p.PLAY_X, p.PLAY_Y], envelopes=approaches,
                clear_plug_pairs=compatible, supported_configurations=list(
                    product(("Front", "Rear"), repeat=len(p.BAYS))))


def _mode(shapes, rise):
    rack = move(shapes["Rack"], dz=rise)
    hardware = {"Rack": rack}
    if rise:
        hardware.update({name: shapes[name] for name in p.BRIDGE})
    device_envelopes = {index: box(x, p.FRONT, rise + p.BASE, p.BAY, p.DEPTH, p.DRIVE[2])
                        for index, x in enumerate(p.BAYS, start=1)}
    return dict(mode="raised" if rise else "standalone", rack_lift_mm=rise,
                loaded_height_mm=rise + p.BASE + p.DRIVE[2],
                drive_paths=_drive_paths(rack, hardware, device_envelopes, rise),
                plug_approaches=_plug_approaches(hardware, device_envelopes, rise))


def check(shapes, guide_height):
    require(guide_height in p.HEIGHTS.values(), f"Unqualified guide height: {guide_height}")
    return dict(rack=_check_rack(shapes["Rack"], guide_height),
                modes=[_mode(shapes, rise) for rise in (0., p.RISE)],
                pending_physical_geometry=["actual port offsets and plug sizes",
                                           "enclosure corner radii and cable bends",
                                           "physical retention"])
