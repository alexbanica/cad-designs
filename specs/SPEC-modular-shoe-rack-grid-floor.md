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
