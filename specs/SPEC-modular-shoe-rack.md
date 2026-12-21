# Modular entryway shoe rack

Status: Approved

Approval: The user replied “approve” to the complete proposed specification
on 2026-12-21.

Date: 2026-12-21

## Purpose and scope

Design **one** freestanding, open shoe rack level for one pair of everyday
shoes. Minimize the PLA needed each time the owner adds a level. The owner
can print one level, use it immediately, then print the same set again and
stack it vertically. All parts, including every joint, must be printable.

This is a new FreeCAD project under `designs/modular_shoe_rack/`. Preserve
all existing designs and the shared CAD workflow. No separate base, cap,
extension kit, horizontal coupling, five-level model, hardware, bought rods,
adhesives, tools for assembly, solid shelf, drip tray or enclosure. Exclude
seating, climbing, carrying a loaded stack, outdoor use and load ratings.

## User requirements and dimensional basis

The user selected FreeCAD, PLA, tool-free joints, one pair up to EU 42 per
level and vertical stacking up to five identical levels. The user decides
how many to print. No measured shoes or entryway dimensions were supplied.
The EU size is a target, not a measured external shoe envelope.

The following are proposed CAD dimensions in mm. X runs across the pair,
Y from front to back and Z up from the floor. Keep the fit dimensions
editable and document the resulting part dimensions and joint clearances.

| Item | Design choice or derivation |
| --- | --- |
| Reference low shoe or trainer | 300 long × 115 wide × 135 high, including the sole |
| Clear width | 250 = two widths of 115 + 10 between shoes + 5 at each side |
| Side frame allowance | 14 per side, giving 278 total width including joints |
| Frame depth | 230, giving 35 toe and 35 heel overhang for a centered 300 shoe |
| Two sole supports | Full-width transverse rails centered at Y = 30 and 200, 170 apart |
| Rail envelope | Up to 278 long × 20 deep × 20 high including ends, with a flat bearing strip at least 12 deep under each shoe |
| Sole plane | Z = 32 on both rails, leaving at least 12 below the rails |
| Stacking pitch | 170 between consecutive sole planes and between consecutive frame bases |
| Clear height under the next rails | At least 150 = 170 − 20, leaving 15 above the reference shoe |

These are design targets for a centered pair with soles bearing on both
rails. Measure the largest shoe externally and check sole contact before
repeating the print. Short soles, high heels, boots and unusually bulky
EU 42 shoes may fall outside this fit. Allow 300 depth for the occupied
level and additional room in front to remove shoes. Do not infer universal
fit from shoe size. No electronics or PCB dimensions apply.

## One repeatable level

1. Use two lightweight open side frames and two transverse rails. Prefer
   interchangeable copies. Integrate the floor contacts, rail seats and
   stacking features into these four parts. Keep the front and back clear
   for access and ventilation. No loose connectors or sacrificial assembly
   parts. Keep reinforcing material at joints and in the load paths.
2. Seat each rail positively at both ends. Use keyed, hand-removable joints
   with bearing faces and stops that resist withdrawal during shoe handling.
   Avoid relying solely on friction or repeated bending of thin PLA tabs.
   Document insertion order, access for release and the designed allowances.
3. Each side frame stands on flat coplanar contacts and has matching upper
   locators and underside recesses. Seat another copy by lowering it vertically.
   Provide positive registration in X and Y, support on shoulders at both
   ends of both frames, and clearance at locator tips. Transfer vertical
   load through the frames. Keep locators clear of the shoes and floor.
   Permit lifting off an unloaded upper level by hand without disturbing
   the rail joints. No special bottom, intermediate or top parts.
4. Preserve the clear opening and both sole supports on each repetition.
   The one-level assembly, parts list, exports and material report are the
   product. Use temporary copies or geometric transforms only to check
   compatibility through five levels. Five is the design limit for this
   check, not a certified safe stack height.

## Filament objective

Minimize the total material for **one complete usable level**, counting
both frames, both rails and all joint features. Use open webs or ribbed
sections with continuous bearing surfaces. Favor flat, support-free printing
and avoid trapped support. Do not sacrifice fit, joint engagement, printable
sections or stability to reduce volume.

- Compare at least two feasible lightweight section choices for the same
  envelope, contacts, rail span and joints. Record section dimensions,
  printability and stiffness tradeoffs, and why any candidate was rejected.
  Keep only one final design. Choose the lowest material option meeting
  the requirements in that comparison.
- Report per-part and total modeled solid volume in cm³, with quantities.
  Show the rail pair's volume saving against a continuous 250 × 230 × 3
  rectangular PLA deck (172.5 cm³) as a geometric benchmark. Require the
  two rails together to use less modeled volume than this deck. The deck
  is a comparison only and has no implied load equivalence.
- Prefer total sliced grams per level when comparable slices are available.
  Use the same PLA profile, nozzle, layer height, walls and infill, count
  supports and adhesion additions, and state the settings. Otherwise use
  CAD volume as a proxy and leave actual filament consumption pending.
  Claim neither a global minimum nor measured savings without evidence.

## Acceptance and validation

- Follow the [FreeCAD procedure](../docs/agents/freecad-validation.md) and
  [repository rules](../AGENTS.md). Use authoritative parameterized Python
  and one editable native assembly with four separate PartDesign bodies,
  constrained sketches, named features and dimensions. Verify recompute,
  valid solids, save/reopen, repeat build and a representative fit change.
  Supply individual print-oriented STL exports and STEP export support.
  Keep generated files and build records local and untracked.
- Check the table dimensions, seating faces, positive joint engagement,
  clearances, assembly and release paths, and unintended intersections.
  Check two reference shoe envelopes side by side, horizontal insertion
  and withdrawal, contact with both rails, and clearance from the next
  level. Verify the standalone level and repeated interfaces through five
  copies at 170 pitch without accumulated offsets or collisions.
- Check the floor support polygon and load paths. Report modeled tipping
  margins for an empty rack, centered pairs and asymmetric single-shoe
  loading through five levels, stating mass and placement assumptions.
  Flag rocking, racking, accidental separation, tip-over, PLA creep and
  joint wear for physical assessment. Static geometry cannot establish
  strength, safe stack height or stability under a push.
- Check every part and plate in the actual print pose against the Bambu
  Lab P2S 256 × 256 × 256 mm nominal limit and AMS 2 Pro compatibility.
  Print side frames flat and long rails flat diagonally. A 278 × 20 rail
  at 45 degrees occupies about 211 × 211 in XY before additions. Account
  for brim, supports and profile exclusions where available. Use separate
  plates as needed. Never silently scale or split. Check all first-layer
  islands, early growth and stability per repository policy.
- Separate CAD, slicer, GUI and physical evidence. Record missing evidence
  explicitly. Leave actual shoe fit, print quality, hand assembly, repeated
  stacking, deflection, sustained loading and tip resistance unverified
  until physically assessed. No unit tests or conventional test-first phase.

## Documentation and preservation

Update the root README and supply project instructions and a project README
covering prerequisites, build and validation, parameters and measurement
guidance, assembly and removal, single-level print quantities and orientation,
material comparison, stack limits and outstanding checks. Explain that adding
a level means repeating the same print list. Document how to try one level
before committing filament to more. Preserve edited native documents and
publish validated outputs with provenance per the shared procedure. No
changes to existing CAD geometry, history or shared validation rules.
