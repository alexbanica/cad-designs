# Modular entryway shoe rack

This project defines one freestanding, open level for one pair of everyday
shoes. It has two braced side frames and two drop-in rails. Repeat the same
four-part print list to add a level. The CAD checks cover up to five levels.
Load capacity and safe stack height remain unverified.

## Dimensions and fit

The supplied use target is one pair of EU 42 everyday shoes. No shoe dimensions
were supplied or measured. The 300 mm length and 135 mm height envelopes are
chosen CAD targets. Shoe width is an adjustable CAD input from
110 to 115 mm. At the 115 mm default, clear width is 250 mm and overall width
is 278 mm. At 110 mm, clear width is 240 mm and overall width is 268 mm. The
clear width expression is twice shoe width plus 20 mm. Overall width adds two
14 mm side allowances. Shoe width is the only supported parameter variation.

Measure the largest shoe externally, including the sole. Allow 300 mm of
occupied depth and room in front to slide shoes out. Check that the sole
actually bears at both rail positions. Short soles, high heels, boots and
bulky trainers may sit poorly even at the target size.

Set `SHOE_WIDTH` in [src/parameters.py](src/parameters.py) and regenerate.
The native `Sizing.ShoeWidth` property also drives rail span and right frame
position for interactive exploration. Keep Python authoritative for rebuilds.
Use the same width for all levels. X is across the pair, Y runs front to back,
and Z is height above the floor. All dimensions below are CAD choices in mm.

| Feature | Dimensions and placement |
| --- | --- |
| Opening | 5 each side, 10 between shoes. Center a 300 long shoe over the 230 depth for 35 overhang at each end. |
| Side frames | 14 thick, shoulder at 170 and key tips at 176. End blocks 44 long × 42 high. Posts, top bar and lower tie 6 wide, tie raised 4 from floor. V braces 1.6 wide. |
| Sole supports | 278 long at default width, 20 deep × 20 high. Centers at Y = 30 and 200, pitch 170. Full 20 bearing strip at Z = 32, underside at 12. Inverted U with 2 top skin and 1.6 ribs. |
| Rail joints | Solid 20 wide heads extend 3.75 from each end into 4 deep outside rebates. The 12 wide neck runs to 14.25 from the end. Head slot 20.5 wide at Z = 17 to 37.5, throat 12.5 wide down to Z = 12. |
| Engagement | 0.25 per sliding face, 3.75 overlap per flank against a 2 minimum, 5 locking drop. The seat carries 198 mm² per end. Remaining end wall 3.75 and upper wall 4.5. |
| Stacking | Keys at Y = 10 and 220, flush with the inside face, 8 × 12 × 6 with 1 lead-ins. Open inner sockets 8.25 × 12.5 × 6.5 give 0.25 at each locating face and 0.5 tip gap. Opposed frames locate X together, each socket locates Y. |
| Vertical space | 170 stacking pitch, 150 clear above soles under the next rails, leaving 15 above the reference shoe. |

## Runtime and commands

Use WSL Linux x86_64 with Python 3.11 or newer and the FreeCAD 26.3 Linux
x86_64 AppImage at `~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`.
The verified AppImage SHA-256 is
`e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`. The runner
uses Linux `renameat2` for guarded publication. It starts the executable
AppImage in console mode with `APPIMAGE_EXTRACT_AND_RUN=1`, `-c` and a private
staged Python entry point. Allow roughly 2.8 GB for temporary extraction.
Windows FreeCAD GUI compatibility is unverified. Run these commands from
`designs/modular_shoe_rack/` with no arguments.

```sh
bash -n scripts/build.sh
bash -n scripts/validate.sh
./scripts/build.sh
./scripts/validate.sh
```

Build has a 180-second budget and writes a new candidate under `staging/`
plus logs. Validation has a 600-second total budget and builds fresh candidates
before publication. On timeout the runner sends TERM to the process group
and KILL after 10 seconds if needed. A failed runtime,
feature, check, report or publication returns nonzero. Commands do not edit
Python sources. Successful publication replaces the project-local model,
exports and validation report as a matched set. The previous valid set is
preserved if publication fails. Do not regenerate over independent GUI edits.
The runner checks published hashes against the last validated record, checks
again before replacement and verifies the files moved to `staging/<run>/previous/`.
Missing provenance or changed documents require a keep/discard decision.
Preserve any kept document, reconcile its edits into Python and validate a
separate candidate before replacing it. On a conflict, keep the backup and
inspect the run log before recovery. The runner refuses to overwrite a
concurrently recreated destination.

The editable native model is `models/modular_shoe_rack.FCStd`. Print one
`FrameLeft`, one `FrameRight`, one `RailFront` and one `RailRear` per level.
The four named STLs and `modular_shoe_rack.step` are in `exports/`. The report is
`reports/validation.json`. It includes source and output hashes,
runtime, commands, parameters and results. See `logs/<run>/run.json`,
`stdout.log` and `stderr.log` for execution details. Staging and all
generated outputs are ignored by Git. Source files under `src/` define the
geometry and parameters.

## CAD validation and acceptance

The validation report records the FreeCAD 26.3 runtime, four named bodies
`FrameLeft`, `FrameRight`, `RailFront` and `RailRear`, one valid solid per
body, editable Sketcher and PartDesign history, persistence after reopen,
exports and geometry comparisons. Acceptance thresholds include 0.01 mm for
named dimensions and placements, 0.01 percent relative volume across repeat
builds, 0.001 mm³ maximum unintended intersection and 0.1 mm STL bound
agreement. The 110 mm case reduces rail span by 10 mm while preserving frame
profile and seat dimensions. Require zero sketch degrees of freedom, no solver
conflicts, redundancy or failed features, unchanged names, feature types,
constraint structure and solid counts on repeat. Reopen STEP and verify four
assembly solids by bounds and volume. Reopen each STL and check positive volume,
closed manifold geometry, self-intersections and oriented bounds.

The checks cover the full lateral entry and vertical drop at both rail ends,
their reverse, and horizontal travel from fully in front to centered and back
for each shoe beside its neighbor and both together, alone and below another
level. Each reference shoe contacts 2,300 mm² on each rail. Transformed copies
check vertical entry, withdrawal, pitch and absence of collisions through five
levels. Only one level is saved.

### Material comparison

Both designs keep the same envelope, bearing strip, seats, stack contacts and
print poses. With PLA and an assumed 0.4 mm nozzle, both have continuous braces
and ribs, four or five nominal nozzle widths across. The thinner option saves
10.35 cm³ per level. The thicker option raises the geometric second moment
for vertical bending by about 15.3% and adds about 4% to the total volume.
The **1.6 mm section** uses less material and passes the same CAD checks.
Neither stiffness in service nor a global material minimum has been established.

| Diagonal and rib (mm) | Each frame × 2 (cm³ each) | Each rail × 2 (cm³ each) | Rails together (cm³) | Whole level (cm³) | Rail midspan I (mm⁴) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.6 | 95.7702 | 32.3912 | 64.7824 | 256.3227 | 3929.19 |
| 2.0 | 97.3511 | 35.9840 | 71.9680 | 266.6702 | 4528.76 |

The selected **rail pair** uses 62.445% less modeled volume than a continuous
250 × 230 × 3 mm deck (172.5 cm³). The deck is a geometric benchmark with no
assumed load equivalence. Actual filament grams remain pending. Compare slices
only with identical PLA profile, nozzle, layer height, walls and infill, counting
all four parts, supports and adhesion additions.

### Static stability

Each of the four feet and corresponding shoulders bears on 512.875 mm².
The frames carry vertical load through these lands. At each floor and stack
interface, the outer contact polygon measures 278 × 230 mm. Assuming uniform
solid density of 1.24 g/cm³ (317.84 g per modeled level) and 0.5 kg per shoe
at its envelope center, the projected mass center must stay strictly inside
that polygon. The nearest edge is 115 mm away for empty or fully paired racks
and 100.79 mm away with a single shoe on the same side of each level.
With only one shoe on top, floor margins for one through five levels are
100.79, 111.48, 115, 115 and 115 mm. Both sides were checked. The smallest
baseline margin across all interfaces is 100.79 mm. These static distances
cannot predict tipping under a push.

## Printing and assembly

Print one PLA part per plate with the P2S and AMS 2 Pro. Use one copy of each
STL. Exports are already centered at (128, 128) with their bed face at Z0.

| Files | Pose from assembly | Extents per plate (mm) |
| --- | --- | --- |
| `FrameLeft.stl`, `FrameRight.stl` | Broad inner face down, +90° and −90° about Y respectively | 176 × 230 × 14 |
| `RailFront.stl`, `RailRear.stl` | Bearing strip down, 180° about X then 45° about Z | 210.718 × 210.718 × 20 |

All fit the nominal 256 mm per-axis envelope before additions. Check actual
profile exclusions, clearances, brim and supports in the slicer. Keep the
original scale and check that all joint gaps stay accessible.

Each part starts as one connected island at Z0. The frames have an open
6,857.699 mm² outline with three braced openings and two keyholes. Check the
1.6 mm diagonals, 6 mm posts and the 12.5 mm socket bridge at 8.25 mm print
height. Rails have a 5,392 mm² strip with 12 mm necks. The 1.6 mm ribs grow
from the continuous 2 mm skin. The report separates actual contours from
support polygons. It checks projected mass at 0.2 and 0.4 mm, then 8, 8.25,
10 and 14 mm for frames and 2 and 20 mm for rails. Margins stay at least
73.07 mm and 10 mm respectively. Inspect the first-layer toolpaths, bridge
direction and long thin sections for warping before printing.

1. Try one level first. Stand the frames with the wider rebates facing out.
   Hold the rails bearing face up, 170 mm apart, with the bottoms 17.25 mm
   above the floor. Slide each frame laterally over both heads through the
   enlarged openings. Lower the rails 5.25 mm to seat all four ends.
2. Check that the heads are flush and both rails sit flat. Try the actual
   shoes and check sole contact, access, deflection, rocking and racking
   before repeating the print list. To disassemble, unload and unstack,
   lift both rails by their accessible spans 5.25 mm and slide the frames
   outward. No tools, adhesive or loose connectors are needed.
3. To add a level, lower the empty assembled copy vertically, sockets over
   the lower keys. Check all four shoulders seat. Lift an unloaded upper
   level straight off by both side frames to leave its rail joints seated.

Use indoors for shoes only. Avoid seating, climbing and carrying a loaded
stack. Check for accidental separation, joint wear, PLA creep and tip risk.
Five levels is the extent of the geometry check, with no certified stack height.

## Evidence limits

The report records CAD validation only. GUI usability, slicer output, print
quality, first-layer adhesion, physical fit, load, deflection, sustained load,
joint wear and tip resistance remain unverified. Do not treat successful
parsing, native recompute, exports, geometric sweeps or static mass checks as
physical evidence. Unit tests and conventional test-first phases are not used
under repository policy. See the shared [FreeCAD validation procedure](../../docs/agents/freecad-validation.md)
and [root repository instructions](../../AGENTS.md).
