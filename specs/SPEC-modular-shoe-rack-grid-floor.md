# Compact shoe rack with a one-piece honeycomb floor

Status: Approved

Approval: The user replied “approve” on 2026-12-21 to the complete compact
236 × 210 mm revision with a single 219 × 210 mm honeycomb panel.
Proposed revision SHA-256
`2b5d770bdd57b8961da695b35a9c179ac1d6377d5592e5c7013566d69e84aa82`.

Date: 2026-12-21

## Purpose and authority

The owner wants continuous support across the 150 mm gap between the original
rails so that shoes are less likely to tip. The honeycomb floor must print as
one part with no joint down the middle. Size a level for one pair of everyday
shoes or one pair of slippers. The Bambu Lab P2S base of 256 × 256 mm is an
upper bound on the assembled footprint. Leave unused space on both axes.

Revise the existing FreeCAD project [modular_shoe_rack](../designs/modular_shoe_rack/README.md).
The [original SPEC](SPEC-modular-shoe-rack.md) and
[original PLAN](PLAN-modular-shoe-rack.md) remain unchanged. This revision
replaces their four-body, rails-only design, width, depth, sole height,
clearance, affected joints, material accounting, exports and validation criteria.
The owner allowed a removable floor above the rails (Option B). Retain that
arrangement. The 278 mm original width exceeds the new limit by 22 mm, so the
frames and rails also change. Use matching parts throughout a stack. Do not
promise interchangeability with the previous rack.

## Fit and dimension basis

The owner specified one everyday pair up to EU 42 or a pair of slippers, indoor PLA use, hand assembly,
repeatable stacking through five levels, the one-piece honeycomb and the new
footprint limit. No physical shoe, entryway or printer measurements were
supplied. All dimensions below are CAD choices or derivations in mm unless
stated otherwise. No electronics or PCBs apply. X runs across the pair, Y
from front to back and Z up from the floor.

| Item | Required design |
| --- | --- |
| Outside envelope | Default 236 × 210 including heads, joints and floor. Maximum nominal 246 × 210 at the widest setting. Shoulders at Z = 170 and tips at 176. |
| Shoes | Allow 300 length and 135 height. Set W to the larger external shoe width, adjustable from 100 to 110 inclusive, default 105. Clear width = 2W + 10, allowing 5 between shoes and 2.5 at each outer side. Previously 10 and 5 respectively. |
| Slippers | Use a second flat-sole reference 270 long × 100 wide × 90 high. Check a pair centered in the same two lanes without changing the level. |
| Side frames | Reduce each side from 14 to 8. Outside width = 2W + 26, giving 226, 236 and 246 at W = 100, 105 and 110 respectively. Keep 44 × 42 end blocks in YZ, 6 posts and ties, 4 lower tie lift and open V bracing. |
| Rails | Overall length equals outside width. Keep 20 × 20 section envelope, 2 top skin, inverted U and centers 30 from the ends at Y = 30 and 180. Center spacing 150, clear span 130. Bottom Z = 12, top Z = 32. Keep continuous full-depth bearing under the floor across the span. |
| Rail joints | Keep keyed lateral entry and 5 drop with 5.25 assembly lift. Flush 20 wide heads extend 2.75 from each end into 3 deep outside rebates. Neck width 12 to 8.25 from end. Keep 20.5 entry width, 12.5 throat, Z = 12 seat, Z = 17 to 37.5 entry, 0.25 per sliding face and 3.75 nominal overlap per flank (minimum 2). |
| Stacking | Keys centered at Y = 10 and 200, flush inside, 4.5 × 12 × 6 with 1 tip lead-ins. Open inside sockets 4.75 × 12.5 × 6.5, 0.25 per locating face, 0.5 tip clearance, 3.25 remaining outer wall. Preserve 170 pitch. |
| Floor | One panel, width = clear width − 1, centered with 0.5 clearance each side, depth 210 from Y = 0 to 210. Default 219 × 210, range 209–229 wide. Underside bears at Z = 32. The 3 thick grid sets the sole plane at Z = 35. |
| Occupied level | With 210 of sole length over the grid, a centered 300 shoe overhangs 45 at each end and a 270 slipper overhangs 30. The next rail underside is 147 above the new floor, leaving 12 above a 135 shoe, previously 150 and 15. The footprint limit covers the rack itself. Allow 300 occupied depth plus front access. |

The 210 depth places 70% of the reference shoe length and about 78% of
the slipper length over the panel. This leaves both ends open and shortens
the unsupported distance between rails. These are geometric projections,
not measurements of actual sole contact. Measure the widest outer points of
both shoes and slippers before printing. W provisionally assumes 105 for
everyday shoes. The previous 115-wide shoe envelope is outside this compact
revision. EU size alone cannot establish fit. Check heel and forefoot support
on one level before repeating it.

## Floor and assembly

1. Deliver one level with two open side frames, two keyed rails and exactly
   one removable honeycomb floor. Use five separate editable PartDesign
   bodies in the same native assembly. The floor is one contiguous solid,
   printable in a single operation. No halves, joined tiles, glue, screws,
   clips, loose connectors or assembly tools.
2. Use regular hexagonal through-openings 12 across flats (about 13.86 across
   corners), at least 1.6 between neighboring openings and a continuous
   solid border at least 3 wide. Distribute complete cells across both
   shoe areas and across the former gap. Omit cells that would cut a border,
   bearing strip or rib root. Avoid thin slivers and isolated islands.
   Keep the top flat and the front and back flush so overhanging soles can
   slide horizontally. No raised rim across the shoe path.
3. Provide uninterrupted 12 deep transverse bearing bands centered over
   each rail. Reinforce the span with five integral longitudinal ribs,
   2.4 wide and 6 below the grid, under continuous solid tracks. Center
   one on the panel, one under each shoe center and one 4 in from each
   side. Run from Y = 40.35 to 169.65, leaving 0.35 to each inner rail
   face. The ribs limit fore/aft travel and the opposed frame ends limit
   sideways travel. Check registration at the limits of play. Gravity
   seats the panel. It must lift off without bending a latch or lifting
   the rails. Do not carry the rack by the floor.
4. Seat the rails in both frames first. Lower the panel from above
   between the frames, ribs down. Stack identical completed levels by
   lowering the underside sockets onto the four keys. Keep vertical loads
   on the shoulders. For removal, unload and unstack by the frames, lift
   the grid vertically, then lift and withdraw the rails. Preserve access,
   open sides, ventilation, flat feet and standalone use.

## Acceptance and regression checks

Follow the [repository rules](../AGENTS.md) and
[FreeCAD procedure](../docs/agents/freecad-validation.md). Preserve any edited
native document and require a keep/discard decision on missing or uncertain
provenance. Recognize and protect the previously validated four-body output
set during the transition to five bodies. Verify exact source and output
identities, staged publication and rollback. Keep generated files local.

- Require authoritative parameterized Python, fully constrained native
  sketches, editable features, one valid nonempty solid per body and no
  failed features or solver errors. Recompute, save, reopen, repeat and
  verify the default and both width endpoints. Preserve native sizing control
  over frame position, rail length and floor fit. Check the five print
  STLs and five-solid assembly STEP. Retain the prior 0.01 mm dimension
  and placement tolerance, 0.01% relative volume tolerance, 0.001 mm³
  unintended intersection ceiling and 0.1 mm STL bound tolerance. Do not
  use tolerances to excuse an oversized design or missing clearance.
- At each width verify the complete installed footprint, assembly and
  reverse release sweeps, rail stops and bearing patches, rib clearance,
  panel seating on both rails, engagement and wall stock. Check the actual
  opening sizes, solid borders, rib continuity, absence of a seam and a
  positive distributed contact area under each reference shoe and slipper
  over the front band, middle of the span and rear band. Verify each flat sole's
  projected center lies inside its own contact polygon. For each footwear
  type check single and paired horizontal insertion and withdrawal with the neighbor and upper
  level present as applicable. Permit intended bearing contact only.
- Check every floor and shoulder support polygon through five temporary
  levels, vertical approach, registration, pitch, tip gaps, load paths
  and collisions. Recalculate strictly positive signed static margins
  including the floor mass, assuming 1.24 g/cm³ uniform solids and 0.5 kg
  per centered item of footwear for both illustrative load cases. Include empty, paired, left/right and top-only cases.
  Do not export additional levels.
- Compare at least two feasible lightweight sections, starting with 1.6
  and 2.0 webs for braces, rail ribs and honeycomb walls. Keep interfaces
  and reinforcement intact. Choose the lightest complete feasible level,
  reporting per-part quantities, section and stiffness tradeoffs, panel,
  rails and whole-level totals. Retain the original 172.5 cm³ deck as a
  rail-only benchmark and upper bound for both rails combined. Report
  grid plus rails separately and compare the panel against a solid sheet
  of its actual dimensions. Prefer comparable PLA slices with identical
  settings and additions where available. Otherwise report CAD volumes
  and leave actual filament grams pending.
- Use one part per plate, frames inner face down, rails bearing down at
  45° and grid flat with the shoe face down and ribs up. The nominal
  default floor pose is 219 × 210 × 9, with 18.5 and 23 edge margins
  when centered. At maximum width it is 229 × 210 × 9 with 13.5 and
  23 edge margins. Check actual manufacturing extents in all axes against
  256 × 256 × 256, profile exclusions, supports, brim and clearances as
  available. Maintain P2S and AMS 2 Pro compatibility. Inspect every
  bed-contact island, contour, area, narrow web, support polygon and early
  growth through joins and section changes. Distinguish CAD fit from
  slicer evidence. Never scale or split the floor to force a fit.
- Preserve the exclusion of unit tests and conventional test-first phases.
  Report CAD, GUI, slicer and physical results separately. The one-piece
  grid removes the joint, but CAD cannot prove resistance to breakage.
  Assess sag, impact when shoes are set down, creep, warping, rocking,
  joint wear, accidental lift and tipping physically before relying on
  repeated use. No load or stack safety rating, seating, climbing, outdoor
  use or transport while loaded.

## Documentation

Update the root and project guides with the revised dimensions, reduced
side and head clearances, five-part print list, orientation, build and
validation commands, preservation behavior, material comparison and limits.
Explain how to check one complete level with real shoes and slippers before printing
more. Repeating the same five parts adds a level. Preserve other designs,
the shared workflow and the original approved artifacts.

## Amendment 1 — 2026-12-24 — Removable stabilization kit for the printed rack

- Amendment ID: SPEC-modular-shoe-rack-grid-floor-A1
- Previous version: Approved original body, SHA-256 `c6ab841635224ebb6b3244837ec99ae613b83abde322e263f8184ca1ba3315f2`.
- Approval: Approved on 2026-12-24
- Request and purpose: The owner reported all four movements on the compact
  rack and requested the proposed three add-ons through `$iterate`. Reduce
  top sway (A), side spreading (B), relative motion between levels (C) and
  rail-joint wobble (D) while reusing every existing printed part.

### Changes against the previous version

| Section / requirement | Before | After | Reason |
| --- | --- | --- | --- |
| Purpose and authority, Floor and assembly 1 | Five parts per level, clips and loose connectors excluded | Keep the five-part level usable alone. Permit only the following optional, independently removable PLA accessories. | Retrofit an assembled rack without drilling, cutting, gluing, screws, tools or replacement parts. |
| Rail joints (D) | Gravity seats four keyed ends | Fit one retained locking insert over each seated head, four per level. | Restrict lift and reduce rocking at its source. |
| Side frames (A, B) | Two low rails connect the sides | Add one single-piece rear crossbar with two integral grips and reinforced corners per level. | Tie the upper posts together and resist sideways distortion. |
| Stacking (C) | Keys locate each level on four shoulders | Fit four external clips across each joint between levels, one at each corner. | Reduce relative sliding and resist corner lift. |
| Outside envelope and access | Dimensions describe the bare level | Report the fitted envelope separately, allowing local projections at the sides, behind the rack and above the top level. Keep both assembled footprint dimensions strictly below 256 mm. | Leave room for grips, hand release and the overhanging footwear. |
| Acceptance and documentation | Base assembly, exports and checks | Deliver the kit separately with fit, interaction and print checks, quantity guide and staged physical trial. | Enable a small first print and preserve the validated rack. |

### Preserved behavior and impact

The existing compact FreeCAD rack at `2d41e5037e39b1dd200d1763fba6ac6ab8849d9f`
is the mating reference. Keep its geometry, native sizing, five-body document,
source-generated outputs, publication checks and original assembly sequence
usable independently. Keep the four-part predecessor outside the compatibility
scope. The owner supplied observations of movement, with no measured displacement,
printed clearances or load data. Dimensions below are nominal CAD values in mm.
Document every new chosen dimension and fit allowance separately from measurements.
No electronics or PCB dimensions apply.

**D — Rail locking inserts.** Install from outside after the heads have fully
seated. The entry roof at Z37.5 and head top at Z32 leave 5.5 of vertical
space for the insert. Actual joint movement is unmeasured. Provide a positive
lift stop, retention against working loose and an accessible finger release.
Take up play at the head or neck as well as limiting lift. Demonstrate reduced
rocking or lateral travel relative to the bare joint, report residual travel
on each axis and keep lift below the 5 locking drop. Preserve full seating,
the 118 mm² seat per end, head capture and the 4.5 roof stock. Keep the insert
clear of the panel and its bearing surfaces. Removing it must restore the
original 5.25 assembly lift and withdrawal path.

**A and B — Rear stabilizer.** Grip both 8 × 6 rear posts from the side or
rear, using vertically separated bearing regions at each end. Reinforce both
corners with integral triangular braces. Restrain both inward and outward
movement and transfer a turning moment at each corner. A tie with freely
pivoting ends would still allow sway. Preserve front access and the original
shoe and slipper paths. The shoe projects to Y255 and Z170. Route the
cross-width span behind the rear edge including panel travel, at or above
Z182 and below the next sole plane at Z205, relative to the level it braces.
Keep descending grips and braces outside the footwear sweeps. Check the
upper rear rail, floor, frame and clips together. Report added height above
the top key tips and added depth, including hand-access requirements.

**C — Stacking clips.** Bridge the outside of each lower frame and the
corresponding upper foot after stacking. Engage both levels and oppose lift
before the 6-high keys can disengage. Reduce horizontal play at the joint.
Retain the 170 pitch, 0.5 key-tip gap and full 292.625 mm² bearing at each
shoulder. Keep all bearing faces, sockets and locating keys clear. The
shoulders carry vertical loads. Each clip must be accessible with the rail
inserts and rear stabilizer installed. Release all four clips on the unloaded
interface before lifting the upper level by its frames.

**Fit and use.** Match the selected W across the stack, including the brace.
Keep the full 100–110 range and 105 default. For N levels supply 4N inserts,
N rear stabilizers and 4(N − 1) clips. A single level needs zero stacking
clips. Support each accessory type independently and the complete kit
together. Fit and remove by hand with the rack unloaded. Allow temporary
unstacking for access. Preserve the gravity-seated one-piece panel, its
±0.5 X and ±0.35 Y travel and vertical removal after unstacking. Provide
clear gripping surfaces. Avoid prying, forced spreading of the printed
frames, unsupported press fits and reliance on permanent PLA deformation.

**Acceptance and regression checks**

1. Provide a separate editable FreeCAD accessory assembly and matching local
   STEP, independently printable STLs for every distinct part and handed
   variant, and validation record. Isolate these from the original runner's
   exact five-STL inventory and native document scan. Use the existing
   project geometry for fit checks. Verify base identities before and after.
   Apply the existing preservation, fully constrained native feature,
   persistence, repeatability, export, tolerance and rollback requirements
   to the kit. Keep all generated data local.
2. At W100, W105 and W110 and any other configured W, inspect actual mating
   surfaces. Compare bare and fitted free travel to first contact for rail
   lift, lateral movement and rotation, post spread and racking, and interface
   translation and corner lift. Show the opposed contacts, lever arms and
   retained engagement that constrain A–D. Distinguish rigid-body travel from
   elastic deflection. Document any intended clip flex, required opening,
   lead-in, return, retention and release. A rigid clash or an assumed
   friction force cannot demonstrate a working fit.
3. Check installation and reverse release, including access to the four
   corners and simultaneous rear grips, upper inserts and stack clips.
   Verify all applicable accessory combinations through five temporary
   levels, the base footwear and panel sweeps, flat feet, full shoulder
   contacts, clearances and footprint at limits of play. Repeat the original
   static support checks with accessory masses included. Keep additional
   levels out of the exports.
4. Report material volume by accessory and quantity, actual oriented print
   bounds and first-layer islands through joins under the original P2S and
   AMS 2 Pro rules. Use one part per plate with a stable face down. Check
   available slicer exclusions, clearances, brim and supports. Preserve the
   one-piece brace and original scale. Keep GUI, slicer, adhesion and physical
   performance evidence separate from modeled fit.
5. Update the root and project guides with compatibility, fitted dimensions,
   part counts, commands, outputs, print poses and installation and removal
   order. Start the physical trial with one insert, then four on one level,
   then the rear brace. Check one clip before printing the remaining three
   for a two-level trial. Compare the same unloaded rack on a flat surface
   before and after each step under repeatable gentle inputs. Record rail-end
   lift and play, front and rear top travel and spread, and sliding and lift
   at each stacked corner. Check repeated hand removal, seating, shoe access,
   wear, creep and cracking. Physical improvement requires a repeatable
   decrease in each targeted movement without loss of fit or damage.
   Report unobserved results as pending. Retain the original use limits and
   exclusion of unit tests. No load or stack-height rating is implied.

### Approval record

On 2026-12-24 the owner replied “approve” to the complete effective SPEC
through `SPEC-modular-shoe-rack-grid-floor-A1`, covering the removable rail
inserts, rear stabilizer, stacking clips and their acceptance criteria.
Presented file SHA-256
`a9a1809ef80c3f41de6d007eb30c0de80dc2a922a0d8a30f4c91fee07c066611`.
The [paired PLAN](PLAN-modular-shoe-rack-grid-floor.md) requires separate
approval of `PLAN-modular-shoe-rack-grid-floor-A1`.


## Amendment 2 — 2026-12-24 — Integrate the stabilizers into the modular shoe rack project

- Amendment ID: SPEC-modular-shoe-rack-grid-floor-A2
- Previous version: SPEC-modular-shoe-rack-grid-floor-A1, effective file SHA-256 `fb5cf7177d810aeb78852f381951c6af342f7fa473a3405601e42b8b00b99a7c`.
- Approval: Approved on 2026-12-24
- Request and purpose: The owner clarified that the three stabilizers belong to the modular shoe rack as project components. Organize their source, commands, guides and generated results within the existing FreeCAD project.

### Changes against the previous version

| Section / requirement | Before | After | Reason |
| --- | --- | --- | --- |
| A1 acceptance 1 and 5, project ownership | A standalone sibling project owns the stabilizers and its guide | `designs/modular_shoe_rack/` owns the rail locks, rear brace and stack clips as component source. Its guide documents both the standard rack and the optional accessories. Remove the sibling project from the delivery tree. | The stabilizers are parts of the modular shoe rack project. |
| A1 acceptance 1, generation and publication | A separate project runs accessory generation and guards its own outputs | The modular shoe rack project exposes an explicit accessory build and validation option. Keep the existing default base commands and base publication paths compatible. Within the same project, give accessory results distinguishable paths and provenance so either configuration can be staged, checked and published without replacing or invalidating the other. | The optional accessories must coexist with the owner's base model and exact five-STL set. |

### Preserved behavior and impact

Use the existing base geometry and printed interfaces at the approved widths.
Preserve the editable base document, the five base STLs, the base STEP and their
validated provenance. The optional accessory document remains an editable record
for the nine accessory bodies and its separate publication protects the existing
validated base document. Export the nine accessory STLs and accessory STEP from
that configuration. Use the same FreeCAD project and centrally documented
commands for both configurations.

Retain the A1 geometry, fit, manufacturing, physical-trial and independent
assurance requirements. Verify that both configurations can coexist, that each
preservation check recognizes its own expected inventory, and that operations on
either configuration leave the other configuration's verified artifacts intact.
Keep generated files out of Git. The existing draft pull request contains staged
CAD evidence. The coupled rail-and-lock and stack-clip motion proofs remain open
acceptance criteria for the integrated project.

### Approval record

The owner replied “approve” on 2026-12-24 to the complete effective specification
through A2. Presented SHA-256 `df939195098f96f9b7a5e7d36fa33f1e0b9f20b7a867adbe61cd4eb3703afe34`.
