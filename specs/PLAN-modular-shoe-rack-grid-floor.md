# Compact shoe rack with a one-piece honeycomb floor

Status: Approved

Approval: The user replied “approve” on 2026-12-21 to the complete
implementation plan for the compact rack with a one-piece honeycomb floor.
Proposed revision SHA-256
`97c6471b34c1877fcace0499dfc7c4454b62eec0a2604d29ca9b1242ee65912b`.

Date: 2026-12-21

## Scope and dependencies

Implement the [approved compact SPEC](SPEC-modular-shoe-rack-grid-floor.md),
SHA-256 `c6ab841635224ebb6b3244837ec99ae613b83abde322e263f8184ca1ba3315f2`.
Keep FreeCAD, the installed Linux 26.3 console, editable native history,
PLA, tool-free joints, stack pitch and one-level delivery. Replace the
278 × 230 four-part rack with the 236 × 210 default five-part design,
revised frames and rails and a single 219 × 210 removable grid. Use the
approved sizes throughout. No compatibility claim for old parts.

The [previous SPEC](SPEC-modular-shoe-rack.md) and
[previous PLAN](PLAN-modular-shoe-rack.md) remain read-only. Work only on
this design, its output transition, direct validation and usage documentation.
Follow [repository instructions](../AGENTS.md), the
[FreeCAD procedure](../docs/agents/freecad-validation.md) and
[local instructions](../designs/modular_shoe_rack/AGENTS.md).
Use the available source and runtime. No broader research, other designs,
new installation, Windows automation, printer operation or shared rule changes.
All linear dimensions are mm. P below means `designs/modular_shoe_rack/`.

## U0 — Entry and preservation

The implementation parent owns Git, workspace, requirements, integration,
checks, publication and acceptance. Verify both effective approvals and
SHA-256 digests in a fresh implementation session. The invoking checkout is
`/home/alexbanica/workspace/cad-designs`, on existing `main` tracking
`origin/main`. Both resolved locally at planning to
`1dfdb8d11a6508578ab62158d1fb647ea726e8bd`, an observation only.
Use `git fetch origin +refs/heads/main:refs/remotes/origin/main`. Record
the fetched base, require compatible local main at that tip, no index
changes or overlap and preserve the unrelated `.codex/agents/developer.toml`
edit. Stop on divergence, unverified upstream or conflict.

Before implementation compare published native documents including ignored
paths against their last validated provenance in each checkout. At planning,
P/`reports/validation.json` for `validate-20261221T120656Z-rilc0ue5` matched
all recorded sources and outputs, including native SHA-256
`da96f7b6230d242db3d1c3db61ec8e795daa4ff06dafee6442b80ab9d13fb231`.
Recheck current bytes. Identify separate historical staging by its run
records and leave it intact. Do not equate source changes with document
edits. Missing or uncertain provenance or a modified document requires a
user keep/discard decision before affected work. Preserve kept edits,
reconcile into Python and validate a separate candidate before replacement.
Never overwrite an unknown document or discard evidence.

Inspect registrations and path before creating a clean detached worktree at
`/tmp/agent-worktrees/cad-designs/modular-shoe-rack-grid-floor`
using `git worktree add --detach` at the refreshed SHA. For this exact
registration with absent directory only, remove the stale registration
without force and verify first. Reuse only proven same-run recovery state.
Verify detached HEAD, common Git directory and clean tree. Capture original
checkout identity, branch, HEAD, pair paths, bytes, hashes, index and HEAD
presence. Copy this pair byte-for-byte, verify and retain the invoking files.
Same-main delivery has no new branch, PR or distinct-branch origin cleanup.
Leave invoking main untouched until U6.

After preservation, verify executable and digest of
`~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`
against P/`src/runner.py` and probe the existing isolated console interface
in WSL Linux x86_64 within 30 seconds. Require version 26.3, usable Sketcher,
PartDesign, Part and mesh interfaces and explicit completion. Retain the
existing Python 3.11+ launcher, Linux no-replace renames and private runtime
directories. Missing capabilities block affected work.

## U1 — Dimensions and shared interfaces

After U0 the parent owns P/`src/parameters.py` and the initial acceptance
section in P/`README.md`. Set the new criteria before modeling. Replace
the old width, joint stock and opening guards, including the obsolete
5 minimum socket wall. Separate rail top Z32 from sole Z35 and derive
overhead from the next rail underside. Centralize all SPEC inputs including
both footwear profiles, floor, ribs, pitch, clearance and material choices.
Retain existing tolerances. Reject nonfinite or out-of-range W and invalid
geometry. Expose explicit frame, rail and floor identities in stable order.
Use `FrameLeft`, `FrameRight`, `RailFront`, `RailRear`, `GridFloor` with
groups `Frames`, `Rails`, `Floor` and shared native `Sizing.ShoeWidth`.
No shoe bodies or extra levels in the master.

| W | Clear width | Outside width and rail length | Panel width |
| ---: | ---: | ---: | ---: |
| 100 | 210 | 226 | 209 |
| 105 default | 220 | 236 | 219 |
| 110 | 230 | 246 | 229 |

Keep depth 210, height 176 and pitch 170. Freeze named dimensions and
expressions, shoe lane centers, component builder signatures, validation
record shape, output identifiers and ownership before U2. Check both endpoints
and default arithmetically. Supply fresh-context workers pinned inputs,
prerequisites, exact permissions, stable unit IDs, five-minute maximum and
single JSON handoffs with status, changes, hashes, evidence and gaps. No
child Git mutations, publication or deployment. Split longer units into
bounded successive assignments. Parent verifies handoffs, serializes shared
paths and runtime, and reports checkpoints with work remaining and actual
commit and push state.

## U2 — Components and publication guards

After U1 run disjoint developer units concurrently within capacity.

- **U2a** owns P/`src/components/frame.py` and `rail.py` in that directory.
  Reuse their parameterized profiles without unnecessary edits. Apply the
  SPEC side, end block, V brace, post, tie, rail, head, neck, seat, rebate,
  key and socket dimensions from U1. Derive mirrored seats at 30 and 180
  and keys at 10 and 200. Verify the 8 side leaves 3.25 socket wall,
  5 stock behind the rebate and 3.75 overlap per flank. Keep inner-face
  frame printing, positive capture, the continuous 20-wide rail top and
  identical copies of each part type.
- **U2b** owns new P/`src/components/floor.py`. Make a native rectangular
  3 thick pad with regular through-pockets and five integral 2.4 × 6 ribs
  joined along their full 129.3 lengths. Use named, fully constrained local
  sketches and normal PartDesign features. Place the grid at X = 8.5 to
  outside width − 8.5, Y = 0 to 210, top Z35, underside Z32, rib bottoms
  Z26. Reserve at least 3 solid perimeter, bands at Y24–36 and 174–186
  and continuous rib roots. Keep flat edges and one connected printable
  solid. No tiles, loose fittings or raised shoe stops.
- **U2c** owns P/`src/runner.py`. Recognize exactly the validated old
  four-STL set or new five-STL set with matching model, STEP and report.
  Distinguish an empty project from partial, mixed, unrecorded, changed
  or symlinked outputs. Select the previous inventory by the validated
  record and verify all hashes. Always demand five STLs for new validation.
  Preserve input hashes, isolated imports, locking, preflight before swap,
  verification of withdrawn identities, exclusive moves, report last,
  installed hash verification, rollback and retained prior files. Record
  previous-set identity and disposition. Keep the two existing shell
  wrappers and P/`.gitignore` unchanged.

### Reversible modeling defaults

Use floor-local X measured from its left edge. For width B = 2W + 9,
rib centerlines are 4, W/2 + 2, B/2, B − (W/2 + 2), B − 4. Every rib runs
from Y40.35 to 169.65. Use the four spaces between these lines as cell
fields. A fixed number of openings permits continuous native sizing without
adding or removing constraints at width changes.

Start with hexagons having vertical flats at ±6 and Y vertices at ±12/√3
relative to their centers. For web t use pitch p = 12 + t. Per field place
three cells centered on the field midpoint and ±p from it in each even
row, two at ±p/2 in odd rows. Use rows j = −5 through 5 centered at
Y = 105 + j × p√3/2 and three-cell rows at Y13.5 and 196.5.
Use the signed index j for parity. The five even rows (−4, −2, 0, 2, 4)
and six odd rows give 5 × 3 + 6 × 2 = 27 central cells per field. Add
the two three-cell end rows for 33 per field and 132 openings overall.
Minimum calculated clearance from a rib edge is 2.8 at W100 and t2.
Verify actual geometry. Omit any conflicting
cells consistently across the range and record any necessary equivalent
layout adjustment. Preserve all specified web, border, distribution and
bearing requirements. Group pockets into bounded sketches or use constrained
native patterns to avoid a single oversized solver problem. Never substitute
static solids or meshes. Keep aperture size constant as W varies.

## U3 — Assembly and inspection

After U2a and U2b the parent owns P/`src/main.py`. Integrate the grid into
the existing document and bind width, rail span, right frame, floor edges,
cell fields and rib positions to named expressions. Extend the existing
feature builder with explicit dimension bindings for the floor instead
of applying the rail midpoint rule to it. Keep the final tip of each body
visible. Integrate U2c before execution.

After U3 assembly handoff, bounded developers own P/`src/validate.py`
for native, export, repeat and print dispatch and new
P/`src/floor_checks.py` for floor geometry, joints with the floor, seating
and footwear checks. Parent integrates and serializes changes to shared
validation, stacking, mass and material calculations. Replace positional
assumptions such as treating all bodies after the frames as rails. Include
the new source in provenance. No unrelated refactor.

## U4 — Ordered validation

Parent runs from P in the detached checkout and again after integration.
No arguments. Unit tests and conventional test-first phases are prohibited
and inapplicable. Use the documented commands in order.

```sh
bash -n scripts/build.sh
bash -n scripts/validate.sh
./scripts/build.sh
./scripts/validate.sh
```

Build stages only. Validation builds fresh candidates. Keep the 180 and 600
second total budgets respectively, TERM then KILL after 10 seconds for the
process group, unique local staging, stdout, stderr, status, explicit marker
and nonzero failure handling. Keep logs and all generated files under P,
ignored. Optimize equivalent geometry checks within budget. A timeout,
missing result or failed requirement blocks acceptance.

1. Recheck preservation. Build and inspect native features before and after
   save, close and reopen. Check all five named bodies and groups, named
   dimensions, expressions, constraints, sketch diagnostics and zero freedom,
   visible tips, successful recompute, one valid positive solid each and no
   unintended intersections. Inspect STEP for five uniquely identified solids
   in assembly position and each reopened STL for identity, positive volume,
   manifold closure, self-intersections and oriented bounds. Retain 0.01 mm
   for dimensions and placement, 0.01% relative volume, 0.001 mm³ maximum
   unintended intersection and 0.1 mm STL bound agreement. Verify actual
   positive fit and hard envelope limits independently.
2. Repeat the selected baseline in separate staging and compare names,
   types, history, constraints, dimensions, placements, counts and volumes.
   Run the same applicable native, export, fit and manufacturing checks at
   W100, W105 and W110. Include the configured width if different. On an
   unsaved reopened copy drive native sizing through both endpoints and
   back, comparing with regenerated geometry including hex and rib positions.
   Verify the U1 table, unchanged depths and joints, constant 0.5 floor
   side play, and 10 mm changes each side of the default in all three widths.
3. Check nominal whole-rack bounds including all five bodies, then swept
   lateral head entry and 5.25 vertical seating and reverse with both rails,
   stops, stock, overlap, actual rail seats (118 mm² each) and all sliding
   clearances. Sweep vertical panel placement and release above the seated
   rails with the next level removed. Check rib-to-rail gaps, bearing and
   lateral restraint at nominal and ±0.5 X and ±0.35 Y travel including
   corners. Permit stop contact only at the relevant limit. Distinguish
   nominal dimensions from free play and ensure even shifted bounds fit.
   Verify complete hex apertures, flat uninterrupted tracks and both 12
   bearing bands, continuous rib joins, no seam and no lift interference.
4. For shoes and slippers separately check both lanes. Measure actual flat
   sole contact on front and rear bands and in the central Y99–111 strip
   excluding holes. Require positive area in each zone and a strictly
   positive projected-center margin in each sole contact hull. Verify
   overhangs 45 and 30, opening 147 and headroom 12 and 57. Sweep one
   envelope beside its neighbor and both together, from fully in front to
   centered and back, standalone and under the next level. Check the
   shoe path against actual frame, floor and upper geometry.
5. Check every level and interface through five temporary transforms at
   multiples of 170. Verify vertical insertion and removal, coplanar
   feet and shoulders (292.625 mm² each), opposing key registration,
   0.5 tip gaps, floor pitch and no collisions or accumulated offsets.
   Use actual contact polygons and full five-body mass, uniform 1.24 g/cm³,
   0.5 kg per centered shoe or slipper. For both types record strictly
   positive signed margins for empty, paired, left and right singles
   throughout and top-only loads at each support. No extra saved levels.
6. Compare feasible 1.6 and 2.0 brace, rail rib and honeycomb webs with
   unchanged interfaces, ribs and bands. Apply the same geometry and
   printability criteria to both. Report cm³ by part with counts, whole
   level, panel, both rails and grid plus rails. Compare rails alone
   against 172.5 cm³ and require less. Compare reinforced panel to B ×
   210 × 3 solid sheet. Include midspan rail section second moment,
   web and rib stiffness considerations and print tradeoffs. Prefer
   comparable complete PLA slices when available, recording profile,
   nozzle, layers, walls, infill, support, adhesion and grams. Otherwise
   use modeled volume and a 0.4 nozzle assumption. Select the lowest
   material feasible level, breaking ties by higher rail second moment.
   Rerun the selected baseline if selection changes. Publish only that
   configuration.
7. For separate centered plates at Z0 use existing frame and rail poses
   and flip the panel 180° about X, flat shoe face down. Check frame
   176 × 210 × 8, diagonal rails (outside width + 20)/√2 on each XY axis
   by 20, and panel B × 210 × 9. Inspect nominal P2S limits on all axes
   and available profile exclusions, clearance, brim and supports. Preserve
   AMS 2 Pro compatibility. Require independent printability, no floating
   starts or scaling and one whole panel. Map each island's true boundaries,
   area, thin necks, growth, joins and projected center against its own
   hull at the first two layers (0.2 per layer absent profile) and through
   all critical heights including the 3 grid-to-rib transition. Assess
   bridge, warping and adhesion risks. Keep usable slicer fit pending
   without slicer evidence. Stop on oversize without silently changing size.
8. Exercise the transition with a byte-verified copy of the previous
   matched set in isolated project staging. Verify successful upgrade
   and prior-set retention. Demonstrate rollback in another isolated
   staging copy using the actual publisher and a complete candidate.
   As the unprivileged owner, make only the disposable candidate's
   `baseline/` directory read-only to prevent moving its children after
   the previous set is withdrawn. Keep the staging root and destinations
   writable. Verify the expected failure, restore that directory's
   original mode and compare the entire restored inventory and hashes.
   Keep both copies under detached P/`staging/`, with their own runner,
   sources, outputs and logs. Verify their resolved project roots before
   execution. Use operational CAD publication checks only.
   Recheck native identities just before live local replacement. Publish
   P/`models/modular_shoe_rack.FCStd`, P/`exports/` containing five
   body-named STLs and `modular_shoe_rack.step`, and
   P/`reports/validation.json` together. Retain source hashes, revision,
   dirty state, dependencies, effective parameters, runtime, commands,
   environment, criteria, results, log paths, output hashes and skips.

## U5 — Assurance and documentation

Select full assurance for coupled geometry, validation and the change to
provenance and publication. Shoe storage is one business domain. CAD,
manufacturing guidance and local output preservation serve that same design,
so no additional planning architect review applies. There are no API or event
changes or explicit contract or security review requests. Reassess on a
scope change.

Freeze the complete integrated diff including new files, pair hashes, base,
trace, commands, results and gaps. One independent code-reviewer covers
U1–U4. Parent assesses every finding and applies a consolidated correction
batch, then reruns affected checks. A distinct qa-agent reviews the final
candidate against the entire trace, with read-only evidence or separately
staged inspection and no publication. Record severity, evidence, benefit,
impact, disposition and amendment class. Repeat the full cycle only for a
confirmed acceptance or required-check failure, regression, incompatible
contract, high/critical security defect or blocked behavior with benefit
exceeding impact. Apply the implementation amendment process where required.

After final QA one documentation-writer owns root `README.md` and the
final P/`README.md`, incorporating U1 criteria. Cover all SPEC documentation
requirements, measured versus chosen values, one-level list, setup, fit,
limitations, five-part assembly, disassembly, stacking, size selection, print
poses, commands, budgets, logs, backups and recovery, validation and material
evidence. Retain the local validation anchor and P/`AGENTS.md` links.
Parent checks all changed paths, links, consistency and whitespace.

## Requirement-to-delivery trace

| SPEC anchor | Units and owned output | Required evidence |
| --- | --- | --- |
| Purpose and authority, both paragraphs | U0–U3, U5, U6, pair and scoped project | Five-part compact FreeCAD level, predecessor hashes unchanged, no other designs |
| Fit and dimension basis, envelope, footwear and overhang rows and fit limits | U1 parameters, U3 sizing and validation, U4.1–4, U5 guides | Width table, shoe and slipper fit, supported length and overhead |
| Fit table, frame, rail, joint and stacking rows | U1, U2a, U3, U4.3–5 | Actual stock, positive engagement, contact, pitch and swept assembly |
| Fit table floor and Floor and assembly 1–3 | U1, U2b, U3, U4.1–4 and 7 | Single solid and STL, actual hex geometry, full tracks, ribs, play, coverage |
| Floor and assembly 4 | U2–U4, U5 guides | Tool-free sequence, vertical access, shoulders, independent repeat |
| Acceptance introduction and bullet 1 | U0, U2c, U3, U4.1–2 and 8, U6 | Preservation, clean upgrade, rollback, persistence, variation, valid exports and provenance |
| Acceptance bullets 2–3 | U3 validation and floor checks, U4.3–5 | Contact zones, individual and paired sweeps, signed margins at all interfaces |
| Acceptance bullet 4 | U2–U4.6, U5 guides | Feasible section comparison, quantities, totals, separate benchmarks and evidence limits |
| Acceptance bullets 5–6 | U4.7, U5 guides | Manufacturing, first-layer and pending observations, no unit tests or physical claims |
| Documentation | U1, U5, U6 | Guides, links, try-one guidance, complete accepted paths, local outputs and Git |

## U6 — Reconciliation and Definition of Done

Parent verifies all tracked, untracked, ignored and staged paths, matching
approved artifacts, unchanged detached base and safe invoking state. Require
another fetch of origin/main with local and remote main still at the original
base. Recheck document preservation in both locations. Transfer only
accepted source and guides by verified path, bytes and mode to invoking main.
Keep its approved pair. Rerun U4 commands there and compare semantic results,
source hashes and actual local output identities before staging. Keep
generated data and records outside Git. Stop on any mismatch.

Stage only the approved grid-floor pair and accepted U1–U5 paths. Inspect
the full staged diff and new files, run `git diff --check` and
`git diff --cached --check` and exclude unrelated changes. Commit on
existing local `main` and non-force `git push origin main`. Verify tracking,
fetched remote SHA, commit paths, exact pair and no pending accepted changes.
Respect remote protections. Never force, divert to another branch or alter
repository rules. Only after verified delivery and durable matching outputs,
archive unique temporary evidence in the main project's ignored logs, verify
its inventory, stage only identical accepted files in the detached worktree,
require its index tree to equal the delivered tree with no unstaged changes,
use non-forced `git switch --detach` to that SHA and remove only that clean
worktree without force. Verify final status.

On blockers exhaust safe independent work. Preserve the workspace, previous
valid outputs and any committed SHA. No incomplete checkpoints on main.
For a failed push verify the retained commit, ancestry, remote, pair and
worktree state before any safe retry. Otherwise report DRAFT, exact evidence
and unmet criteria. Completion requires all trace criteria, assurance,
documentation, local publication, verified main delivery and safe cleanup.
Report CAD, GUI, slicer and physical evidence separately, including pending
shoe fit, adhesion, impact, sag, joint wear, creep, rocking, tipping and
stack-height limits. No physical or load certification.

## Planning assurance

On 2026-12-21 an independent plan-readiness-reviewer checked the complete
plan against the approved SPEC, project instructions, FreeCAD procedure and
relevant source. The first review of draft SHA-256
`39016c8be0bee232295ce9508996c4b1a2d749e67827981c83384c12ed7db554`
questioned the row count. Independent enumeration confirmed 33 openings per
field. The revision clarifies the signed row indices and the isolated
rollback exercise. The reviewer retracted the count finding and reported
no outstanding gaps after checking the revised plan, including the trace,
preservation, dependencies, validation, assurance and delivery. The reviewed
revision before this record had SHA-256
`81ea8764c9c3255e1df64805e1ad33d922548657f228cf1648bc859d0b60b23c`.
This was a static review. Native geometry, execution time, rollback behavior,
slicer fit and physical performance remain unverified for the new design.
