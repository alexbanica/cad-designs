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

**Draft.** The kit is an optional PLA retrofit integrated into the compact modular shoe rack project. It has four rail locks and one rear stabilizer per level, plus four stack clips for each interface between levels. The original five-part level remains usable without the kit. Match one width across every rack level and accessory. The reference widths are W100, W105 and W110 mm. `WIDTH_DEFAULT` in `src/stabilizers/parameters.py` selects the configured width and defaults to W105. The editable sizing control and build parameters accept widths from 100 through 110 mm.

### W105 rail-lock exports

Both tongue profiles are available as standalone print exports. Choose the
profile that seats and releases by hand at each corner of your printed rack.

| Variant | CAD tongue width × insertion length × thickness |
| --- | --- |
| [Wide tongue](artifacts/rail-lock-variants/exports/wide-tongue/) | 20.3 × 7.9 × 4.9 mm |
| [Narrow tongue](artifacts/rail-lock-variants/exports/narrow-tongue/) | 18.3 × 6.9 × 4.9 mm |

Each directory contains the front-left, front-right, rear-left and rear-right
STLs. Use the named corner part and print with the broad exterior face down.
The [rear stabilizer](artifacts/rail-lock-variants/exports/RearStabilizer.stl)
is shared by both variants. Print it with the rear face down.
These exports support individual fit checks. Full kit validation is still pending.

### Fit and parts

The rail locks install over the four fully seated rail heads on each level. The rear stabilizer spans the rear posts and braces their corners. Stack clips attach externally at the four corners of an interface between adjacent levels. Vertical loads remain on the rack's shoulders. A single level needs no stack clips. For N levels, print 4N rail locks, N rear stabilizers and 4(N − 1) stack clips.

The kit is designed around the compact rack's W100/W105/W110 cases, whose base widths are 226/236/246 mm. The assembled footprint must stay below 256 mm on X and Y. Each separately printed part must fit the nominal P2S 256 × 256 × 256 mm build volume in its print orientation. The targeted correction probe reported clearances for adjacent nonmating parts and updated support results at the reference widths. This is modeled evidence. Profile exclusions, usable slicer fit, supports, brim and actual part fit remain unverified.

### Printing and quantities

| Part | Quantity per level or interface | W105 print bounds in mm | W105 CAD volume per piece |
| --- | --- | --- | --- |
| Rail lock | Four per level | 23.40 × 26.00 × 12.55 | 2.296 cm³ |
| Rear stabilizer | One per level | 242.00 × 129.00 × 72.00 | 75.994 cm³ |
| Stack clip | Four per stacked interface | 50.74 × 22.58 × 12.30 | 2.333 cm³ |

Print one part per plate in indoor PLA with the supplied orientation. Put the rear face of the brace down and the broad exterior face of each lock and clip down. The local STLs are centered in the nominal plate envelope. Within each lock and clip family, the front-left and rear-right are rigid copies, as are the front-right and rear-left. Use the named corner parts for assembly. At W100 and W110 the brace print width is 232 and 252 mm respectively, with the other two dimensions unchanged. W110 leaves 2 mm on either side in the centered pose before any brim or slicer exclusions.

| Levels | Locks | Braces | Clips | W105 total CAD volume |
| --- | --- | --- | --- | --- |
| 1 | 4 | 1 | 0 | 85.18 cm³ |
| 2 | 8 | 2 | 4 | 179.69 cm³ |
| 3 | 12 | 3 | 8 | 274.20 cm³ |
| 4 | 16 | 4 | 12 | 368.72 cm³ |
| 5 | 20 | 5 | 16 | 463.23 cm³ |

Each modeled pose starts with one connected bed island. The staged result records island contours, narrow chords, sampled growth and downward-facing areas for slicer review. The volumes are solid CAD volume. Check filament use, profiles, brim and supports in the slicer for the P2S and AMS 2 Pro setup.

| Width | Nominal fitted single level X × Y × Z in mm | Five-level seated X × Y upper bound in mm |
| --- | --- | --- |
| W100 | 232 × 224 × 200 | 234.47 × 227.78 |
| W105 | 242 × 224 × 200 | 244.47 × 227.78 |
| W110 | 252 × 224 × 200 | 254.47 × 227.78 |

At nominal placement the brace projects 14 mm behind the base and 24 mm above the top key tips. The nominal five-level height is 880 mm. Leave additional rear and side room for hand access and withdrawal.

The owner supplied the movement observations and use target. The interface dimensions come from the existing rack geometry. Accessory dimensions and fit allowances are CAD choices, recorded in [the parameter source](src/stabilizers/parameters.py). The owner measured a 20.42 mm wide by 5.18 mm high opening and a 5.22 mm thick printed tongue. The revised tongue is 4.9 mm thick and 20.3 mm wide in CAD, with the original 7.9 mm insertion length and nominal 0.10 mm head gap. The nominal CAD roof gap is 0.50 mm. The updated rail locks still need a physical fit and release check. The brace uses 50 mm separation between the post bearing centers and opposed 0.12 mm nominal tie-jaw gaps. The clip has nominal guide and jaw gaps of 0.08 and 0.12 mm. These clearances are sensitive to print accuracy.

### Stabilizer commands and files

Use Linux x86_64 under WSL with Python 3.11 or newer and the executable FreeCAD 26.3 AppImage at `~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`. The recorded runtime SHA-256 is `e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`. Windows FreeCAD compatibility is unverified. From `designs/modular_shoe_rack/`:

```sh
bash -n scripts/build.sh
bash -n scripts/validate.sh
./scripts/build.sh --stabilizers
./scripts/validate.sh --stabilizers
```

Build is limited to 180 seconds and validation to 600 seconds. `--stabilizers` selects the kit while the no-argument commands select the base rack. Each command writes a unique `logs/<run>/` record and `stdout.log`/`stderr.log`, and stages outputs under `staging/<run>/`. The stabilizer build command stages its native document; stabilizer validation stages the native document, nine named STL files and STEP under `staging/<run>/baseline/`. Staging is not published output. Only a complete successful validation can publish the matched set under `artifacts/stabilizers/models/modular_shoe_rack_stabilizers.FCStd`, `artifacts/stabilizers/exports/` and `artifacts/stabilizers/reports/validation.json`. Current evidence has not published any kit files. The kit commands record and compare the base rack's installed output hashes before and after each run.

Before regeneration, stop if the target native document has missing provenance or provenance that does not establish source equivalence. Preserve the document and resolve whether to keep independent edits before continuing. Publication checks preserve prior outputs and keep a backup for rollback; if publication conflicts, retain and inspect the backup and run logs.

The accessory export directory is reserved for nine body-named STL files and `modular_shoe_rack_stabilizers.step`. Generated files, staging and logs are ignored. Python under `src/` is authoritative.

### Stabilizer CAD validation and acceptance

The expected native inventory is four `RailLock` bodies, one `RearStabilizer` and four `StackClip` bodies, grouped by function. Each body must have one valid positive solid, a visible final feature and fully constrained sketches. Validation checks an independent rebuild, save and reopen, a native drive through both width endpoints, nine manifold print meshes and nine uniquely matched STEP solids. It uses 0.01 mm for dimensions and placement, 0.01% relative volume, 0.001 mm³ maximum unintended interference and 0.1 mm STL bound agreement. Positive clearance and P2S limits retain their own bounds.

The corrected-runner native build completed and recorded persistence checks in `logs/stabilizers-build-20261224T132914Z-uxrhno4a/run.json`. Full validation `logs/stabilizers-validate-20261224T132928Z-a0hrsw1m/run.json` completed native, export and pose work but failed the coupled modeled-fit evidence gate at W100, W105 and W110. Rail-lock/rail and stack-clip/interface admissible motion is not fully bounded by the current modeled checks; witness paths alone cannot bound all poses, and the reported coupled rocking/contact-patch conditions remain unresolved. The nine STLs, native model and STEP are staged under `staging/stabilizers-validate-20261224T132928Z-a0hrsw1m/baseline/`, not published. This supersedes earlier fit-probe evidence as the current full-validation result. The corrected-runner base build completed in `logs/build-20261224T132835Z-ytf8cvrj/run.json`. Base validation passed in `logs/validate-20261224T134129Z-dm3i4o5n/run.json` and published the matched base set. Isolated checks exercised both build orders and verified rejection of partial inventories, unexpected native documents and concurrent commands. Installed coexistence, isolated kit replacement and rollback require a validated kit set. GUI review, slicer review and the physical trial remain pending.

Treat every result as modeled CAD evidence. It does not establish slicer toolpaths, first-layer adhesion, physical fit, rail retention, reduced movement, strength, safe loading, wear, creep, tip resistance or a rated safe stack height. No physical trial results are available.

### Installation and removal

Work with the rack unloaded on a flat surface. Install rail locks only after all four rail heads on that level are fully seated. Fit one lock over each rail head from the outside and confirm each release tab remains reachable. Install the rear stabilizer from behind the rack around both rear posts. Keep its two grips engaged and both corner braces seated. On a two-level rack, lower the upper level onto the four keys and shoulders, then fit one clip at each outside corner. Confirm clips bridge both the lower frame and corresponding upper foot. Do not force parts or pry against the printed frame.

To remove accessories, unload the rack and remove all four clips from the affected interface first. Release the clips at their accessible tabs and lift the upper level vertically by its frames. Remove the rail locks from outside using their finger releases. With the level unstacked, open the brace's four post catches and withdraw it about 10 mm. Then flex the two tie wings outward to clear the top tie and pull the brace rearward. Lift the floor vertically after removing the brace. When reinstalling, seat the floor first, hold the tie wings open until they clear the rear posts, then advance the brace until the post catches seat. If an accessory will not release by hand, stop and inspect alignment rather than forcing it.

### Staged physical trial

Print one rail lock first. Check that it installs on a fully seated head, limits lift without blocking full seating, releases by finger and does not obstruct the panel. If that check succeeds, print and fit all four locks on one level. Next print and fit one rear brace. Check both grips and corner braces, shoe and slipper access, and panel removal. Then print one stack clip and check installation, release and engagement on a two-level unloaded rack. Only after that succeeds should the remaining three clips be printed for a two-level trial.

Compare the same unloaded rack on the same flat surface before and after each step using repeatable gentle inputs. Record rail-end lift and play, front and rear top travel and spread, and sliding and lift at every stacked corner. Check repeated hand removal and seating, shoe access, wear, creep and cracking. Record the setup and observations. A physical improvement requires a repeatable reduction in each targeted movement without loss of fit or damage. Leave unobserved results marked pending. Do not carry a loaded rack or use it for seating, climbing or outdoors. No load or stack-height rating is implied.

See the [approved accessory specification](../../specs/SPEC-modular-shoe-rack-grid-floor.md), the [paired plan](../../specs/PLAN-modular-shoe-rack-grid-floor.md), and the [shared FreeCAD procedure](../../docs/agents/freecad-validation.md).
