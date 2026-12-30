"""Inspect native rack geometry and independent drive paths in both setups."""
import Part

import parameters as p
from components.rack import index_seats
from geometry import V, bounds, box, clear, drives, filled, move, near, require


def _check_rack(rack):
    measured = [near(value, expected, label) for value, expected, label in zip(
        bounds(rack), (0, 0, 0, p.W, p.D, p.BASE + p.GUIDE_H),
        ("X minimum", "Y minimum", "Z minimum", "X maximum", "Y maximum", "Z maximum"),
    )]
    floor = box(0, 0, 0, p.W, p.D, p.BASE)
    filled(rack, floor, "Uninterrupted base")
    wall = box(0, p.WALL_Y, p.BASE, p.W, p.WALL, p.WALL_H)
    filled(rack, wall, "Full-width shared wall")
    filled(rack, box(0, p.REAR, p.BASE, p.W, p.STOP, p.REAR_H), "Rear stop")

    extra_volume = 0.
    for index, (x, thickness) in enumerate(p.GUIDES, start=1):
        filled(rack, box(x, p.FRONT, p.BASE, thickness, p.GUIDE, p.GUIDE_H),
               f"Front guide {index}, joined to rear face of wall")
        filled(rack, box(x, p.REAR - p.GUIDE, p.BASE, thickness, p.GUIDE, p.GUIDE_H),
               f"Rear guide {index}, joined to stop")
        clear(rack, box(x, p.FRONT + p.GUIDE, p.BASE, thickness,
                        p.DEPTH - 2 * p.GUIDE, p.GUIDE_H), f"Open guide span {index}")
        extra_volume += thickness * 2 * p.GUIDE * p.GUIDE_H
        filled(rack, box(x, p.FRONT - 1, p.BASE, thickness, 2, p.WALL_H),
               f"Continuous guide {index} to shared wall joint")
        clear(rack, box(x, p.WALL_Y, p.BASE + p.WALL_H, thickness, p.WALL,
                        p.GUIDE_H - p.WALL_H), f"Plug approach to guide {index}")
    for index, x in enumerate(p.BAYS, start=1):
        clear(rack, box(x, p.FRONT, p.BASE, p.BAY, p.DEPTH, p.GUIDE_H),
              f"Unobstructed bay {index}")

    profile = [V(0, y, z) for y, z in (*p.RAIL, p.RAIL[0])]
    rail = Part.Face(Part.makePolygon(profile)).extrude(V(p.W, 0, 0))
    seats = []
    for name, dimensions in index_seats():
        seat = box(*dimensions)
        clear(rack, seat, f"{name} opening")
        rail = rail.cut(seat)
        seats.append(dict(name=name, bounds_mm=list(bounds(seat))))
    filled(rack, rail, "Full sloped rail with unblocked ends and six seats")
    rear_stop_volume = p.W * p.STOP * p.REAR_H
    near(rack.Volume, floor.Volume + wall.Volume + rear_stop_volume + extra_volume + rail.Volume,
         "Rack geometry volume", p.NOISE)

    throat = p.RAIL[1][0] - p.RAIL[0][0]
    crown = p.RAIL[2][0] - p.RAIL[3][0]
    overhang = (crown - throat) / 2
    require(overhang > p.SLIDE, "Rail lacks positive dovetail engagement")
    return dict(
        bounds_mm=measured, floor_mm=[p.W, p.D, p.BASE],
        bed_contact_mm2=p.W * p.D, guide_projections_mm=[p.GUIDE, p.GUIDE],
        wall_mm=[p.W, p.WALL, p.WALL_H], rear_stop_mm=[p.W, p.STOP, p.REAR_H],
        guide_height_mm=p.GUIDE_H, guide_widths_mm=[width for _, width in p.GUIDES],
        guide_open_span_mm=p.DEPTH - 2 * p.GUIDE,
        bay_opening_mm=[p.BAY, p.DEPTH], bay_pitch_mm=p.PITCH,
        exposed_drive_height_mm=p.DRIVE[2] - p.GUIDE_H,
        centered_drive_clearance_mm=[(p.BAY - p.DRIVE[0]) / 2, (p.DEPTH - p.DRIVE[1]) / 2],
        centered_drive_gap_mm=p.PITCH - p.DRIVE[0],
        usable_rail_length_mm=p.W, rail_throat_mm=throat, rail_crown_mm=crown,
        rail_flank_overhang_mm=overhang, index_seats=seats,
    )


def _drive_paths(shapes, alternate, rise):
    mode = "standalone" if rise == 0 else "raised"
    obstacles = {"Rack": move(shapes["Rack"], dz=rise)}
    if rise:
        obstacles.update({name: shapes[name] for name in p.BODIES[3:]})
    neighbors = dict(zip((f"Drive{i}" for i in range(1, 5)), drives(rise)))
    profiles = p.PROFILES[-1:] if alternate else p.PROFILES[:-1]
    result = []
    for length, depth, height in profiles:
        hub = p.profile(length, depth, height)
        # Standard clips arrive at the Acer (outer) position. Alternate
        # clips arrive already installed at their qualified innermost seats.
        shift = 0 if alternate else hub["shift"]
        hardware = {
            "ClipLeft": move(shapes["ClipLeft"], dx=shift, dz=rise),
            "ClipRight": move(shapes["ClipRight"], dx=-shift, dz=rise),
            "Hub": box(p.CX - length / 2, hub["center_y"] - depth / 2,
                       rise + p.BASE, length, depth, height),
        }
        paths = []
        for (name, drive), left in zip(neighbors.items(), p.BAYS):
            fixed = obstacles | hardware | {key: value for key, value in neighbors.items() if key != name}
            start_z = rise + p.BASE
            travel = max(bounds(shape)[5] for shape in fixed.values()) - start_z + p.DIM
            # The union of the vertical paths from every legal upright bay
            # position is an exact prism, not a discretized sweep.
            envelope = box(left, p.FRONT, start_z, p.BAY, p.DEPTH, p.DRIVE[2] + travel)
            for obstacle, shape in fixed.items():
                clear(envelope, shape, f"{mode}, hub {length:g}, {name} full path vs {obstacle}")
            floor_contact = drive.Faces
            contact_area = sum(face.Area for face in floor_contact
                               if abs(bounds(face)[2] - start_z) <= p.DIM
                               and abs(bounds(face)[5] - start_z) <= p.DIM)
            near(contact_area, p.DRIVE[0] * p.DRIVE[1], f"{name} floor contact area")
            paths.append(dict(bay=name, drive_bounds_mm=list(bounds(drive)),
                              upward_travel_mm=travel, floor_contact_mm2=contact_area))
        result.append(dict(hub_mm=[length, depth, height], drive_paths=paths))
    return dict(mode=mode, rack_lift_mm=rise, profiles=result)


def check(shapes, alternate):
    return dict(rack=_check_rack(shapes["Rack"]),
                modes=[_drive_paths(shapes, alternate, rise) for rise in (0., p.RISE)])
