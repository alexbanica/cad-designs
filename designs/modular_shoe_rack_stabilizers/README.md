# Modular shoe rack stabilizer kit

**Draft.** The kit is an optional PLA retrofit for the compact modular shoe rack. It has four rail locks and one rear stabilizer per level, plus four stack clips for each interface between levels. The original five-part level remains usable without the kit. Match one width across every rack level and accessory. The reference widths are W100, W105 and W110 mm. `WIDTH_DEFAULT` in `src/parameters.py` selects the configured width and defaults to W105. The editable sizing control and build parameters accept widths from 100 through 110 mm.

## Fit and parts

The rail locks install over the four fully seated rail heads on each level. The rear stabilizer spans the rear posts and braces their corners. Stack clips attach externally at the four corners of an interface between adjacent levels. Vertical loads remain on the rack's shoulders. A single level needs no stack clips. For N levels, print 4N rail locks, N rear stabilizers and 4(N − 1) stack clips.

The kit is designed around the compact rack's W100/W105/W110 cases, whose base widths are 226/236/246 mm. The assembled footprint must stay below 256 mm on X and Y. Each separately printed part must fit the nominal P2S 256 × 256 × 256 mm build volume in its print orientation. The targeted correction probe reported clearances for adjacent nonmating parts and updated support results at the reference widths. This is modeled evidence. Profile exclusions, usable slicer fit, supports, brim and actual part fit remain unverified.

## Printing and quantities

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

The owner supplied the movement observations and use target. The interface dimensions come from the existing rack geometry. Accessory dimensions and fit allowances are CAD choices, recorded in [the parameter source](src/parameters.py). The starting lock has a 5.3 mm tongue and nominal 0.10 mm head and roof gaps. The brace uses 50 mm separation between the post bearing centers and opposed 0.12 mm nominal tie-jaw gaps. The clip has nominal guide and jaw gaps of 0.08 and 0.12 mm. These clearances are sensitive to print accuracy.

## Runtime, commands and files

Use Linux x86_64 under WSL with Python 3.11 or newer and the executable FreeCAD 26.3 AppImage at `~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`. The recorded runtime SHA-256 is `e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`. Windows FreeCAD compatibility is unverified. From this directory:

```sh
bash -n scripts/build.sh
bash -n scripts/validate.sh
./scripts/build.sh
./scripts/validate.sh
```

Build is limited to 180 seconds and validation to 600 seconds. Commands write unique staging and log directories. A successful build writes a staged native document. Full validation is responsible for matching native and export publication and for preserving or rolling back existing output sets. Do not treat staging as published output. Stop before replacing a native document if its provenance is absent or does not establish source equivalence. Preserve the document and resolve whether to keep independent edits before regeneration. If a publication conflict occurs, retain and inspect the backup and run logs.

The intended generated files are `models/modular_shoe_rack_stabilizers.FCStd`, one STL for each of the nine bodies plus `exports/modular_shoe_rack_stabilizers.step`, and `reports/validation.json`. Run records, standard output and errors are under `logs/<run>/`. Generated files, staging and logs are ignored. Python under `src/` is authoritative. The current documented evidence is staged only. No kit files have been published.

## Validation

The expected native inventory is four `RailLock` bodies, one `RearStabilizer` and four `StackClip` bodies, grouped by function. Each body must have one valid positive solid, a visible final feature and fully constrained sketches. Validation checks an independent rebuild, save and reopen, a native drive through both width endpoints, nine manifold print meshes and nine uniquely matched STEP solids. It uses 0.01 mm for dimensions and placement, 0.01% relative volume, 0.001 mm³ maximum unintended interference and 0.1 mm STL bound agreement. Positive clearance and P2S limits retain their own bounds.

The native staged build completed successfully with FreeCAD 26.3 and recorded persistence checks. The comprehensive validation run completed its native, export and pose work at the reference widths, but failed its fit-evidence gate. It reported incomplete bounds for admissible coupled motion, including coupled rocking and whether clip witness points stay registered to finite contact patches. A later targeted correction probe passed continuous brace checks, adjacent nonmating clearances and support updates at W100, W105 and W110. The final-source build in `logs/build-20261224T125120Z-_nfnfhe_/run.json` also passed. The full candidate and evidence are in `staging/validate-20261224T123810Z-b5s2r8x_/`. Its `baseline/` contains the staged native model and mesh and STEP outputs. The targeted checks are under `staging/review-probe-hsGJNhhp/`. These checks do not replace a passing full validation. Publication and isolated replacement or rollback have not been exercised. The kit therefore remains Draft.

Treat every result as modeled CAD evidence. It does not establish slicer toolpaths, first-layer adhesion, physical fit, rail retention, reduced movement, strength, safe loading, wear, creep, tip resistance or a rated safe stack height. No physical trial results are available.

## Installation and removal

Work with the rack unloaded on a flat surface. Install rail locks only after all four rail heads on that level are fully seated. Fit one lock over each rail head from the outside and confirm each release tab remains reachable. Install the rear stabilizer from behind the rack around both rear posts. Keep its two grips engaged and both corner braces seated. On a two-level rack, lower the upper level onto the four keys and shoulders, then fit one clip at each outside corner. Confirm clips bridge both the lower frame and corresponding upper foot. Do not force parts or pry against the printed frame.

To remove accessories, unload the rack and remove all four clips from the affected interface first. Release the clips at their accessible tabs and lift the upper level vertically by its frames. Remove the rail locks from outside using their finger releases. With the level unstacked, open the brace's four post catches and withdraw it about 10 mm. Then flex the two tie wings outward to clear the top tie and pull the brace rearward. Lift the floor vertically after removing the brace. When reinstalling, seat the floor first, hold the tie wings open until they clear the rear posts, then advance the brace until the post catches seat. If an accessory will not release by hand, stop and inspect alignment rather than forcing it.

## Staged physical trial

Print one rail lock first. Check that it installs on a fully seated head, limits lift without blocking full seating, releases by finger and does not obstruct the panel. If that check succeeds, print and fit all four locks on one level. Next print and fit one rear brace. Check both grips and corner braces, shoe and slipper access, and panel removal. Then print one stack clip and check installation, release and engagement on a two-level unloaded rack. Only after that succeeds should the remaining three clips be printed for a two-level trial.

Compare the same unloaded rack on the same flat surface before and after each step using repeatable gentle inputs. Record rail-end lift and play, front and rear top travel and spread, and sliding and lift at every stacked corner. Check repeated hand removal and seating, shoe access, wear, creep and cracking. Record the setup and observations. A physical improvement requires a repeatable reduction in each targeted movement without loss of fit or damage. Leave unobserved results marked pending. Do not carry a loaded rack or use it for seating, climbing or outdoors. No load or stack-height rating is implied.

See the [base rack guide](../modular_shoe_rack/README.md), the [approved accessory specification](../../specs/SPEC-modular-shoe-rack-grid-floor.md), the [paired plan](../../specs/PLAN-modular-shoe-rack-grid-floor.md), and the [shared FreeCAD procedure](../../docs/agents/freecad-validation.md).
