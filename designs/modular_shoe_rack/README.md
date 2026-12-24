# Modular entryway shoe rack

One level holds one pair of everyday shoes or slippers. It contains two side frames, two keyed rails, and one removable, one-piece honeycomb floor. Repeat this five-part set for each level. The geometric checks cover up to five levels. Load capacity and a safe stack height remain unverified.

## Dimensions and fit

The requested use target was one everyday pair up to EU 42 or slippers. Shoe measurements were not supplied. The 300 × 135 mm shoe and 270 × 100 × 90 mm slipper envelopes are CAD choices, as are the 210 mm panel depth and all fit allowances. Check actual shoes before printing more than one level. The supported `Sizing.ShoeWidth` numeric input is 100–110 mm. FreeCAD clamps edits to that interval. Python dimensions reject nonfinite and out-of-range values. Set `SHOE_WIDTH` in [src/parameters.py](src/parameters.py) for regenerated geometry. Keep one width across a stack.

| Shoe width W | Clear width | Outside width and rail length | Panel width |
| ---: | ---: | ---: | ---: |
| 100 mm | 210 mm | 226 mm | 209 mm |
| 105 mm default | 220 mm | 236 mm | 219 mm |
| 110 mm | 230 mm | 246 mm | 229 mm |

The outside dimensions include the 8 mm side frames. Clear width is `2W + 10`. The 10 mm allowance gives 5 mm between shoes and 2.5 mm at each outer side. The panel is clear width minus 1 mm, leaving 0.5 mm each side. Its depth is 210 mm. A centered 300 mm shoe overhangs the panel 45 mm at each end. A 270 mm slipper overhangs 30 mm. These projections do not establish actual sole contact. Measure the widest outer points and check heel and forefoot support on a complete level. The stack pitch is 170 mm. At the default 105 mm, the occupied level has 147 mm from the new floor to the next rail underside, leaving 12 mm above the chosen 135 mm shoe envelope and 57 mm above the 90 mm slipper envelope. Allow 300 mm occupied depth plus front access.

The frame shoulders are at Z170 and tips at Z176. Rails are 20 × 20 mm, with tops at Z32 and bearing undersides at Z12. Their centers are Y30 and Y180, 150 mm apart, with 130 mm clear span. The floor is 3 mm thick, with its shoe face at Z35. The 20 mm rail heads extend 2.75 mm into 3 mm rebates. Each 12 mm neck fits a 12.5 mm throat. The 20.5 mm entry spans Z17–37.5. Sliding faces have 0.25 mm clearance, and the seated heads retain 3.75 mm overlap per flank. Keys are at Y10 and Y200, 4.5 × 12 × 6 mm with 1 mm lead-ins. Open sockets are 4.75 × 12.5 × 6.5 mm, with 0.25 mm locating-face clearance, 0.5 mm tip clearance and 3.25 mm outer wall. Use indoor PLA and matching compact parts throughout each stack.

## Runtime and commands

Use WSL Linux x86_64, Python 3.11 or newer, and `~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`. The validated runtime SHA-256 is `e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`. The runner starts FreeCAD in console mode with `APPIMAGE_EXTRACT_AND_RUN=1`, `-c`, and a private staged entry point. Allow about 2.8 GB for temporary extraction. Windows FreeCAD interoperability is unverified. Run from `designs/modular_shoe_rack/` with no arguments.

```sh
bash -n scripts/build.sh
bash -n scripts/validate.sh
./scripts/build.sh
./scripts/validate.sh
```

Build has a 180 second budget. Validation has a 600 second total budget. Both write staging and logs. On timeout, the runner sends TERM to the process group and KILL after 10 seconds. Failures return nonzero. Commands do not edit Python sources. Successful publication replaces model, exports and validation report as a matched set. Existing output identities and hashes are checked before replacement. Prior files are retained in `staging/<run>/previous/`, and rollback protects a failed publication. If the native document changed independently or source equivalence is uncertain, decide whether to keep those edits before regeneration. Kept edits must be reconciled into source and validated in a separate candidate. On conflict, preserve the backup and inspect the run logs.

The editable document is `models/modular_shoe_rack.FCStd`. Print one each of `FrameLeft`, `FrameRight`, `RailFront`, `RailRear` and `GridFloor`. Five named STLs and `modular_shoe_rack.step` are under `exports/`. The `reports/validation.json` file records sources, outputs, runtime, commands, parameters and results. Run details are in `logs/<run>/run.json`, `stdout.log` and `stderr.log`. Generated outputs, staging and logs are ignored by Git. Python source under `src/` is authoritative.

## CAD validation and acceptance

The verified report records five editable PartDesign bodies grouped as Frames, Rails and Floor, one valid solid per body, the default 105 mm setting, repeated-build match, and native unsaved width sequence 100, 110, 105 mm matching regenerated cases. The complete default assembly is 236 × 210 × 176 mm. Acceptance tolerances are 0.01 mm for dimensions and placement, 0.01% relative volume, 0.001 mm³ maximum unintended intersection and 0.1 mm STL bound agreement. Require zero solver degrees of freedom, no solver errors, and a valid native model after reopen. Reopen STEP and require five solids. Require every STL to be closed, manifold, free of self-intersections and positive in volume. The generated default floor has 132 regular hexagonal apertures, 12 mm across flats, at least 1.6 mm web, at least 3 mm border, two 12 mm bearing bands and five integral ribs 2.4 mm wide × 6 mm high. Ribs run Y40.35–169.65 and join the grid over 2.4 × 129.3 mm each. Registration checks cover the permitted play and preserve panel seating and bearing on both rails.

The comparison assessed 1.6 and 2.0 mm diagonal and rib sections. The validated material selection is 1.6 mm, chosen by lowest complete feasible CAD volume and then highest rail section second moment. At 1.6 mm, each frame is 52.611 cm³, each rail 26.263 cm³, panel 97.895 cm³, grid plus rails 150.422 cm³, and whole level 255.644 cm³. At 2.0 mm, each frame is 53.484 cm³, each rail 29.424 cm³, rails total 58.848 cm³, grid plus rails 156.743 cm³, and whole level 263.711 cm³. Widening the lattice spacing preserves panel volume. Rail midspan second moment is 3929.19 mm⁴ at 1.6 mm and 4528.76 mm⁴ at 2.0 mm. The panel is 29.05% below a solid sheet of its actual 219 × 210 × 3 mm dimensions (137.97 cm³). The rail pair is 69.55% below the 172.5 cm³ continuous 250 × 230 × 3 mm benchmark. These figures compare the modeled volumes of the two sections. Actual filament grams and comparable slicer estimates remain pending.

## Printing, assembly and trial

Print one PLA part per plate with the Bambu Lab P2S and AMS 2 Pro. The table lists the default print poses and extents.

| Part | Pose | Extents (mm) |
| --- | --- | --- |
| `FrameLeft`, `FrameRight` | broad inner faces down, +90° / −90° about Y | 176 × 210 × 8 |
| `RailFront`, `RailRear` | bearing strip down, 180° about X then 45° about Z | 181.019 × 181.019 × 20 |
| `GridFloor` | shoe face down, ribs up, 180° about X | 219 × 210 × 9 |

The default rails measure 181.019 × 181.019 × 20 mm. At maximum W110 each diagonal rail is 188.090 × 188.090 × 20 mm. The centered default floor has 18.5 and 23 mm edge margins. At maximum width it is 229 × 210 × 9 mm with 13.5 and 23 mm margins. Nominal envelope fit does not establish slicer fit. Check profile exclusions, supports, brim and clearances at actual extents. Do not scale or split.

CAD first-layer analysis recorded one connected bed-contact island per part.
Each frame has 6,602.5 mm² of modeled bed contact, including 1.6 mm diagonal
webs. Growth was sampled at print Z0.2, 0.4, 4.5, 4.75, 5 and 8 mm. Inspect
the 12.5 mm socket bridge in the slicer. Each default rail has 4,632 mm² of
modeled bed contact with 12 mm necks. Growth was sampled at print Z0.2, 0.4,
2 and 20 mm. Inspect the long rail walls for distortion in a trial print.

The grid has a 219 × 210 mm bounding footprint and 29,528.6 mm² of modeled
bed contact. The 1.6 mm webs surround the openings, inside the continuous
border. The five 2.4 mm ribs start at print Z3 and rise to Z9, each with a
continuous 2.4 × 129.3 mm root. Growth was sampled at print Z0.2, 0.4, 3,
3.2, 3.4 and 9 mm. The reported projected centers stay inside their support
hulls through the sampled sections. Inspect the long grid edges for lifting
or warping during the trial print. Slicer first-layer and toolpath review
and physical adhesion are pending.

Hold both rails at entry height, 5.25 mm above their seats. Align frame openings with the rail heads and slide the frames over both heads at both ends. Lower the rails to their seats, passing the entry lip for the final 5 mm locking drop. Then lower the floor from above between the frames with ribs down. Gravity seats the removable floor. Lift the panel vertically to remove it while the rails stay seated. Carry the unloaded rack by its frames. Stack identical completed levels by lowering the upper level's sockets over the four lower keys. Unload and unstack before disassembly, lift the floor, then lift and withdraw the rails. No tools, adhesive or loose connectors are used.

Print and check one complete level with real shoes and slippers before repeating it. Assess fit, sole support at front, middle and rear, access, panel seating, deflection, rocking, racking and accidental lift. Try one additional level and remove it again before relying on repeated stacking. Do not carry a loaded rack. Avoid seating, climbing and outdoor use. Physical breakage resistance, impact, creep, warping, retention cycles and tip resistance are unverified.

## Evidence limits

The report records modeled CAD checks and generated outputs. GUI usability, Windows interoperability, slicer output, filament grams, first-layer adhesion, physical fit, load safety, deflection, sustained load, wear and tip resistance remain unverified. Keep CAD, slicer and physical evidence separate. Unit tests and conventional test-first phases are not used under repository policy. See the shared [FreeCAD validation procedure](../../docs/agents/freecad-validation.md) and [root repository instructions](../../AGENTS.md).

## Optional stabilizer kit

See the [modular shoe rack stabilizer kit](../modular_shoe_rack_stabilizers/README.md) for optional rail locks, a rear brace and stack clips. The kit is still Draft pending complete validation.
