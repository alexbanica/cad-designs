# Four-drive USB rack

## Validation

From `designs/four_drive_usb_rack`, use Git on PATH, Python 3.11+ and Linux WSL x86_64 FreeCAD
26.3 at `~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`.
Run `./scripts/build.sh` (default) or `./scripts/build.sh --alternate-clips`
(replacement pair) to stage separate candidates only under `staging/<run>/`.
Run `./scripts/validate.sh` to build fresh default, repeat and alternate
candidates from `src/` and publish only a verified default model, seven STLs,
assembly STEP and matching `reports/validation.json`. Logs stay in `logs/<run>/`.
Allow 300 seconds per build or 900 for validation. Timeout or interruption
terminates the console process group (TERM, then KILL after 10 seconds).
Errors exit nonzero. Preserve existing models and resolve any mismatch with
the recorded native hash before regeneration. Prior sets are backed up.

Require Rack, ClipLeft, ClipRight, FrameLeft, FrameRight, BarFront and BarRear,
each one valid positive solid with editable features, zero sketch freedom,
redundancy or conflicts, before and after reopening. Check all dimensions
below within 0.01 mm, never round up minimum clearances, and reject unintended
intersections over 0.000001 mm³. Compare feature structure, solver state, poses,
dimensions, joint clearances and volumes (0.001% relative) across repeat builds.
Require seven placed STEP solids and closed oriented connected bed meshes
(0.05 mm tessellation, 0.10 mm bounds budget, 1% volume), individual first
contacts and 256 mm per-axis plate limits. Check access, flexure travel,
retention, withdrawal, air space and static support in both configurations.
Only the 105, 95 and 85 × 9 × 30 mm profiles with the standard clips and
85 × 8 × 32 mm with alternate clips qualify. The alternate must shift the
arm rearward 1 mm and raise the hook 2 mm on the unchanged rack and bridge.

## Devices and dimensions

Use the rack on a shelf, or add the four-piece bridge above two desktop drives.
The hub faces you. X runs to the right, Y toward the rear, Z upward. Dimensions
are in mm. The three enclosures use [published dimensions and listing
identities](../../specs/SPEC-four-drive-usb-rack.md#hardware-reference-dimensions).
The photo establishes the lower drives' pose. No physical measurements, PCB
dimensions, port offsets or connector sizes were supplied.

| Device | Installed X × Y × Z | Design allowance |
| --- | --- | --- |
| Four Seagate STKN4000400 portable cases | 20.9 × 80 × 115.3 each | 22.5 × 81.6 openings on 28 centers, 0.8 per side when centered |
| Acer UH501 B0CPSSD43L | 105 × 9 × 30 | 106 between stops, 9.6 between arm and wall, 0.5 vertical play |
| Two Seagate STKP6000400 desktop cases | 41.9 × 178.75 × 125 each | 6 between, 14.35 outboard per side, 30 above vents |

All remaining dimensions are CAD choices or derived values. The continuous
112.5 × 109.4 × 3 floor starts at the front left. The wall spans Y21.8–24.8
and rises 26 above the floor. The rear stop starts at Y106.4 and is 3 thick
and 8 high. Guides rise 50 and extend 16 from each end, leaving 49.6 open.
Outer guides are 3 thick, dividers 5.5. Centered drives have 7.1 between
enclosures and 65.3 exposed at the top. Smaller drives can lean. Allow 53
empty rack height and 118.3 loaded, plus connectors, cable bends and room to
lift each drive straight up.

### Hub and cabling

Slide each handed shoe inward from its own end. Lift the small inboard tab
to clear the index tooth, then release into the selected seat. Check both shoes
are locked before pressing the hub down on its long edge with ports up. The
back rests toward the shared wall. Its port face clears the wall by 4. Install
each drive vertically with USB up. Disconnect a drive before lifting it out.
For hub removal unplug all leads, pull both tall arms forward and lift the
hub. The index locks stay engaged. With the hub out, lift one tab and slide
that clip outward, leaving its mate installed. Leave room beside the rack.

| Pair and hub length | Inward shift per side | Clear port span | Hub center Y | Hook underside above floor |
| --- | --- | --- | --- | --- |
| Acer 105 | 0 | 93 | 17 | 30.5 |
| Same section 95 | 5 | 83 | 17 | 30.5 |
| Same section 85 | 10 | 73 | 17 | 30.5 |
| Synthetic 85 × 8 × 32 | 10 | 73 | 17.5 | 32.5 |

For the synthetic example print only ClipLeft and ClipRight from
`staging/<alternate-run>/alternate/exports/` after the alternate build. The
default remains installed. The end stops are 2 × 9 × 4, with 0.5 per end.
Arms start at X4.75 and X102.75 on the Acer, each 5 wide and 2 thick with
a 1 outside root radius. Hooks project 1.6 with a 0.8 nose and 45° lead-in.
Allow at least 1.6 forward movement per arm. Front and back clearance is 0.3
each when centered. Hook overlap ranges from 1.0 to 1.6 (1.3 centered).
The shoe follows a 1:2 dovetail with 0.25 horizontal flank allowance and
0.25 above the crown. Each tooth engages 1 and must lift 1.25 for sliding.
The 2 × 3 tip has 0.25 clearance per side. After its 0.25 lead-in the
2.5 × 3.5 straight section seats against all four pocket walls, with zero
designed lateral play while locked. The remaining 0.75 of engagement exceeds
the shoe's 0.5 vertical clearance. Check seating and release on a trial print.
A tight land can bind and a loose one can reduce the port opening or hook
overlap. The tab end needs about 1.77 of lift. Check the fit by hand before
seating the hub.

Four evenly spaced 16 × 12 plug housings are an illustrative assumption.
Centerlines are 7.8 from the guides (7.3 alternate), leaving 1.8 or 1.3 behind
a centered plug. Check actual spacing, especially the outer plugs near the
hooks. Verify end access above the low stops for the host lead and auxiliary
USB-C input. Check cable routes, bend space and simultaneous power and data
operation with the actual four drives before relying on this setup.

### Bridge sequence

1. Place the two 10 wide frames feet down, catches inward, 118.5 apart inside.
   The 160 × 6 foot length and height give a 138.5 × 160 footprint. Orient
   the 14 deep × 10 high crossbars with the center lips facing away from the
   rack. Lower them over the keys until seated on both shoulders. Check all
   four teeth have returned over the bars. Socket flank allowance is 0.30.
2. With the hub and drives out, lower the rack between side cheeks and end
   lips onto the bars at shelf Z165. Check the two side catches overlap the
   exposed floor edges by 1. Leave both hub clips attached. Install the hub
   and drives. Center the lower drives under the rack with vents up. They
   extend 9.375 past both ends of the feet. Leave the sides, front, rear and
   the air space up to Z155 clear. Allow 138.5 × 178.75 × 283.3 in service
   plus hand, plug and cable space. Either disconnected lower drive can
   slide out toward the front.
3. Unload the upper rack. Flex the two side catches outward 1.3 and lift the
   rack straight up. Remove the lower devices before dismantling the bridge.
   Support both frames, press the two exposed tabs on one bar 1.3 toward
   the rear (+Y), lift the bar, and repeat for the other. Keep loads off
   during handling. The bridge stands without the lower drives.

## Files and printing

Python in [src](src/) defines the parts. Start in [parameters.py](src/parameters.py)
for dimensions, transforms, clearances and poses. Edit the arm offset, hook
height and stops there and in [clips.py](src/components/clips.py) for a new
section. Requalify the reference dimensions, space on the seat, wall, hook
engagement, end approaches and plug checks before using another hub. Only
the four tabulated profiles are covered. Use the validated native assembly
`models/FourDriveRack.FCStd` for the editable grouped bodies. Reflect GUI
changes in Python before rebuilding. `exports/FourDriveRack.step` uses shelf
coordinates in the raised pose. The individual `exports/<body>.stl` files
start at bed Z0. Print one per plate, one copy each.

| Files | Pose | Use |
| --- | --- | --- |
| Rack | Flat continuous underside down | Both setups |
| ClipLeft and ClipRight | Outer X side down | Both setups |
| FrameLeft and FrameRight | Broad outside face down | Bridge only |
| BarFront and BarRear | Flat bearing underside down | Bridge only |

Start with single-material PETG, also suitable for a single AMS 2 Pro feed.
The side pose keeps arm flex in the layer plane. Use accessible removable
support under the inset arm and hook from the bed (3.5 offset). Inspect
the index tooth, release tab, side cheeks and frame latches for overhangs.
Keep support out of mating grooves, sockets and spring gaps. Check that the
latches can flex without splitting or permanent set, especially where motion
crosses layers. Reject a cracked or incompletely engaged part. Inspect
support removal and the initial toolpaths before printing.

The [FreeCAD procedure](../../docs/agents/freecad-validation.md) covers
preservation and validation. Runs use an exclusive lock, private offscreen
console and matched source and output hashes. Only the listed arguments are
accepted. A publication journal protects the prior set under
`staging/<run>/previous/`. A later preflight can restore an unambiguous
interrupted transaction. Preserve all files on conflicting recovery or
unknown provenance and decide which edits to keep before continuing.
See `staging/<run>/candidate.json` for builds and the validation report for
the published inventory, solver, clearance, first-layer and repeat evidence.

Static checks use uniform 1.25 g/cm³ plastic, a 45 g hub and 260 g per drive
at enclosure centers. They cover the bare bridge, empty rack, four drives and
either outside bay alone. Lower drives contribute no weight. Infill, cable
loads and dynamic forces can change stability. CAD checks do not establish
strength, cooling, shelf fit, actual plug fit, retention cycles, electrical
operation or safe loaded transport. GUI and Windows compatibility are pending.
No active slicer profile, exclusion zones, support footprints, brim or physical
print evidence were available. Check the complete plate in the active P2S
profile and verify adhesion and fit in hardware.

### First-layer observations

Each CAD pose starts as one island at Z0. Sections at 0.2, 0.4 and 1 retain
that footprint and a positive local balance margin. No separate islands need
a later join. Dimensions below exclude any slicer additions.

| Part | Plate X × Y × height | Contact per copy (mm²) | Footprint and narrow features |
| --- | --- | --- | --- |
| Rack | 112.5 × 109.4 × 53 | 12,307.5 | Full rectangle |
| Standard clip | 32.9 × 21.25 × 28.5 | 69.74 | Shoe and stop, 4.5 × 21.25 overall, 1.25 web above groove and 0.875 at front lip |
| Alternate clip | 34.9 × 21.25 × 28.5 | 69.99 | Same lip and web, slightly longer shoe back |
| Frame | 173.8 × 160 × 14 | 5,946 | Open frame with 6 foot, 14 uprights, 10 upper rail |
| Crossbar | 138.5 × 16.75 × 12.7 | 1,819 | 14 deep strip with two socket holes and 2 borders |

The clips have the least initial balance margin (about 2.2). Inspect the
thin lip and the later start of the supported arm. Review temporary support
for the frame's projecting keys, cheeks and catches from the open outer side.
The key stems bend toward the back in the layer plane, while the rack catches
bend across layers. Check latch roots and spring return on an unloaded print.
