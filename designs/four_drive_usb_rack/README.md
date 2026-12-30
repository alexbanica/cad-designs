# Four-drive USB rack

## Validation

From `designs/four_drive_usb_rack`, use Git on PATH, Python 3.11+ and Linux WSL
x86_64 FreeCAD 26.3 at
`~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`.
The runner requires an executable AppImage with this exact SHA-256 digest
`e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`.

- `./scripts/build.sh` builds and checks a baseline candidate under
  `staging/<run>/baseline/` without publishing. Allow 300 seconds.
- `./scripts/validate.sh` builds fresh baseline, repeat and guide45 cases
  from `src/`. Only the checked baseline replaces the active assembly,
  five STLs, STEP and `reports/validation.json`. Allow 900 seconds total.

Both commands take no arguments. The retired `--alternate-clips` option fails
before staging. Logs stay in `logs/<run>/`. Timeout or interruption terminates
the console process group (TERM, then KILL after 10 seconds). Errors exit
nonzero. Preserve existing models and resolve any mismatch with the recorded
native hash before regeneration.

Require Rack, FrameLeft, FrameRight, BarFront and BarRear, each one valid
positive solid with editable features, zero sketch freedom, redundancy or
conflicts, before and after reopening. Check dimensions within 0.01 mm,
never round up minimum clearances, and reject unintended intersections over
0.000001 mm³. Compare feature structure, solver state, poses, dimensions,
joint clearances and volumes (0.001% relative) across repeat builds.
Require five placed STEP solids and closed oriented connected bed meshes
(0.05 mm tessellation, 0.10 mm bounds budget, 1% volume), individual first
contacts and 256 mm per-axis plate limits. Check access, flexure travel,
retention, withdrawal, air space and static support in both configurations.

Only the dimensions below qualify. Both baseline builds use 50 mm guides.
The validation-only guide45 case removes exactly the top 5 mm of all ten
guides. Empty height falls from 53 to 48 mm and exposed drive height rises
from 30 to 35 mm. Verify unchanged floor, stops, bay widths, seated poses,
bridge fit and loaded heights of 83 and 248 mm. Repeat native, motion,
exchange and print checks for this case.

## Devices and dimensions

Use the rack directly on a shelf or clip it to the four-piece bridge above
two desktop drives. Place each portable drive on its long narrow edge.
Choose USB facing front or rear independently for each bay. The new rack and
bridge fit each other. Do not mix them with the earlier 109.4 mm deep design.

All dimensions are in mm. The enclosure sizes come from the
[published hardware references](../../specs/SPEC-four-drive-usb-rack.md#hardware-reference-dimensions).
The photo establishes the lower drives' pose. No physical measurements,
PCB dimensions, port offsets or connector sizes were supplied.

| Device | Installed X × Y × Z | Design allowance |
| --- | --- | --- |
| Four Seagate STKN4000400 portable cases | 20.9 × 115.3 × 80 each | 22.5 × 116.9 openings on 28 centers, 0.8 per side and end when centered |
| Two Seagate STKP6000400 desktop cases | 41.9 × 178.75 × 125 each | 6 between, 14.35 outboard per side, 30 above vents |

All remaining dimensions are CAD choices or derived values. X runs right,
Y toward the rear and Z upward from the front left underside of the
112.5 × 122.9 × 3 floor. Each drive rests along its full length. The bay
extends from Y3 to Y119.9. Five guides at each end rise 50 above the floor,
covering Y3–19 and Y103.9–119.9 with 84.9 open between. Outer guides are
3 thick and dividers 5.5. Centered drives have 7.1 between them and 30
exposed above the guides. Smaller cases can lean or slide farther.

### Loading and cabling

Lower each drive vertically between the guides, then plug it in directly.
Disconnect that drive before lifting it straight out. To reverse it, turn
it 180° about Z outside the rack. Leave enough overhead space to lift the
bottom clear of the guides. The rack is 53 high empty and 83 loaded.

At each end of each bay two 3 × 3 × 3 corner stops restrain sliding along Y.
Each has a 1 mm wide root outside the bay so it joins the guide along a face.
The stops leave a 16.5 mm opening at the floor and the full 22.5 mm width above them.
The access checks assume a centered plug 16 wide and 12 high extending
30 mm straight out from either drive end through the available play. Check
actual port positions, case corner radii, retention, plug dimensions and
cable bend space on your hardware. Verify power and data operation separately.

### Bridge sequence

1. Place the two frames, each 10 mm wide, feet down and catches inward,
   with 118.5 mm between their inner faces. The 160 mm long, 6 mm high feet
   give a 138.5 × 160 mm footprint. Orient the 14 mm deep × 10 mm high
   crossbars with the center lips facing away from the
   rack. Lower them over the keys until seated on both shoulders. Check all
   four teeth have returned over the bars. Socket flank allowance is 0.30.
2. Lower the empty rack between the side cheeks and end lips onto the bars
   at shelf Z = 165 mm. The bars bear at Y = 0–14 mm and
   Y = 108.9–122.9 mm. Locator play is 0.25 mm per face. The end lips rise
   2.7 mm above the bars. Check both side catches overlap the exposed floor
   edges by 1 mm. Load the drives.
3. Center the lower drives with vents up and rear leads clear. They extend
   9.375 mm past both ends of the feet. Leave the sides, front, rear and air
   space up to Z = 155 mm clear. Allow 138.5 × 178.75 × 248 mm in service plus hand,
   plug and cable space. Either disconnected lower drive can slide out
   toward the front. The bridge stands without the lower drives.
4. Unload the upper rack. Flex both side catches outward 1.3 mm and lift the
   rack straight up. Remove the lower devices before dismantling the bridge.
   Support both frames, press the two exposed tabs on one bar 1.3 toward
   the rear (+Y), lift the bar, and repeat for the other. Keep loads off
   during handling.

## Files and printing

Python in [src](src/) defines the parts. Start in [parameters.py](src/parameters.py)
for dimensions, transforms, clearances and poses. Use the validated native
assembly `models/FourDriveRack.FCStd` for the editable grouped bodies. Reflect GUI
changes in Python before rebuilding. `exports/FourDriveRack.step` uses shelf
coordinates in the raised pose. The individual `exports/<body>.stl` files
start at bed Z0. Print one per plate, one copy each.

| Files | Pose | Use |
| --- | --- | --- |
| Rack | Flat continuous underside down | Both setups |
| FrameLeft and FrameRight | Broad outside face down | Bridge only |
| BarFront and BarRear | Flat bearing underside down | Bridge only |

Start with single-material PETG, also suitable for a single AMS 2 Pro feed.
Review temporary support for projecting keys, cheeks and catches from the
open outer side. Keep support out of sockets and spring gaps. The key stems
bend toward the back in the layer plane, while the rack catches bend across
layers. Check latch roots and spring return on an unloaded print. Reject any
cracked or incompletely engaged part. Inspect support removal and the initial
toolpaths before printing.

### Publication and evidence

The [FreeCAD procedure](../../docs/agents/freecad-validation.md) covers
preservation and validation. Runs use an exclusive lock, private offscreen
console and matched source and output hashes. Validation moves the complete
prior set and report into `staging/<run>/previous/` before installing the new
set, with the report last. This preserves both old clip STLs when upgrading
from the validated seven-body design. Existing staging and logs are retained.
A later preflight can restore an unambiguous interrupted transaction.
Preserve all files on conflicting recovery or unknown provenance and decide
which edits to keep before continuing. See `staging/<run>/candidate.json`
for builds and the validation report for the published inventory, solver,
clearance, first-layer and repeat evidence. The repeat and guide45 files
remain under their case names in the validation staging directory.

Static checks use uniform 1.25 g/cm³ plastic and 260 g per portable drive
at enclosure centers. They cover the bare bridge and both setups empty,
full and loaded in either outside bay alone. Lower drives contribute no
weight. Infill, cable loads and dynamic forces can change stability.
CAD checks do not establish strength, cooling, shelf fit, actual plug fit,
retention cycles, electrical operation or safe loaded transport. GUI and
Windows compatibility are pending. No active slicer profile, exclusion
zones, support footprints, brim or physical print evidence were available.
Check the complete plate in the active P2S profile and verify adhesion and
fit in hardware.

### First-layer observations

Each CAD pose starts as one island at Z0. Sections at 0.2, 0.4 and 1 retain
that footprint and a positive local balance margin. No separate islands need
a later join. Dimensions exclude slicer additions.

| Part | Plate X × Y × height (mm) | Contact per copy (mm²) | Footprint and narrow features |
| --- | --- | --- | --- |
| Rack | 112.5 × 122.9 × 53 | 13,826.25 | Full rectangle |
| Frame | 173.8 × 160 × 14 | 6,081 | Open frame with 6 mm foot, 14 mm uprights, 10 mm upper rail |
| Crossbar | 138.5 × 16.75 × 12.7 | 1,819 | 14 mm deep strip with two socket holes and 2 mm borders |

The narrowest bed sections are the 2 mm socket borders. Inspect them in the
slicer along with the later overhang at each bar's end lip. The 45 mm guide
variation has the same bed contacts and a 48 mm rack print height.
