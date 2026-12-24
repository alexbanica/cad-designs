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

## Amendment 1 — 2026-12-24 — Deliver the removable stabilization kit by pull request

- Amendment ID: PLAN-modular-shoe-rack-grid-floor-A1
- Previous version: Approved original body, SHA-256 `43f85dda8572efb31b262623e6ab8ade75ca203b4fe7110e95cc0ef1d6acf29a`.
- Approval: Approved on 2026-12-24
- Request and purpose: The owner requested all three retrofits through
  `$iterate` and approved [SPEC-modular-shoe-rack-grid-floor-A1](SPEC-modular-shoe-rack-grid-floor.md#amendment-1--2026-12-24--removable-stabilization-kit-for-the-printed-rack)
  on 2026-12-24. Approved effective SPEC SHA-256
  `fb5cf7177d810aeb78852f381951c6af342f7fa473a3405601e42b8b00b99a7c`.
  The owner selected “Use a pull request for this kit and let me merge it
  on GitHub (override direct delivery for this task)” on 2026-12-24.

### Changes against the previous version

| Section / requirement | Before | After | Reason |
| --- | --- | --- | --- |
| Scope, U0 and U6 | Build the compact rack and publish on main | Deliver a separate FreeCAD kit from a detached checkout via `feat/modular-shoe-rack-stabilizers` into a PR targeting `main`. Owner merges. | Preserve printed parts and honor the explicit delivery override. |
| U1–U3 | Modify frame, rail, panel and the rack publisher | Use the compact rack as a read-only reference. Build four rail locks, a one-piece rear brace and four corner clips for one representative interface. | Address D, A/B and C independently and together. |
| U4 | Rebuild the rack and upgrade its four-STL inventory | Validate the kit against real rack geometry, measure travel and clearance, publish and exercise recovery only in the kit project. | Protect the five-part model and its exact inventory. |
| U5, trace and completion | Review and document a five-part level | Apply full assurance to kit and mating checks, document staged trials, verify PR head and keep local exports available. | Distinguish modeled engagement from observed improvement. |

### Preserved behavior and impact

The original U0–U6 describe the delivered rack. Execute K0–K6 below for this
revision. Retain FreeCAD, the original fit and footwear requirements, printed
interfaces and safety limits, the [repository rules](../AGENTS.md), the
[FreeCAD procedure](../docs/agents/freecad-validation.md) and the existing
[rack guide](../designs/modular_shoe_rack/README.md). Work within this repo.
Exclude changes to the earlier four-part pair, base geometry, runner, output
inventory, shared rules and other designs. Use existing runtime and direct
dependencies only. Installation, printer operation and Windows automation
are outside scope. Linear dimensions below are in mm.

#### K0 — Entry, preservation and isolated checkout

The implementation parent owns scope, Git, worktrees, shared interfaces,
integration, execution, findings, acceptance and PR delivery. In a fresh
implementation session verify both effective A1 approvals, full hashes and
original bodies. Let R be `designs/modular_shoe_rack/` and K be the new
sibling `designs/modular_shoe_rack_stabilizers/`. Separate projects keep K's
native assembly out of R's document scan and exact five-STL inventory.

At planning, `/home/alexbanica/workspace/cad-designs` is on `main`, equal
to remote `main` at `2d41e5037e39b1dd200d1763fba6ac6ab8849d9f`. That commit
defines the mating geometry. R's published set matched its validated run
`validate-20261221T152834Z-gpexwdlr`, including native SHA-256
`870194aad54940fe028c2fa26f9c4edce8c21a2f805d543afa51d695dad6c087`.
Record current evidence again. Inspect ignored paths, verify both projects'
published inventories against their own last validated provenance in each
checkout, and distinguish recorded staging runs from published documents.
An empty project is valid. Pause affected work on independent native edits
or uncertain equivalence for the owner's keep/discard decision. Preserve
kept edits and reconcile in source with separate candidate validation before
replacement. Any necessary base change needs separate authority.

Verify `origin` is `alexbanica/cad-designs`. Check local and remote refs and
attachments. Require the new delivery branch absent. Run
`git fetch origin +refs/heads/main:refs/remotes/origin/main`, record the
refreshed SHA and use that tip. Require invoking main at the same tip and
R source, dependencies and interfaces identical to the mating reference.
Stop on unverified upstream, divergence, overlap, staged changes, branch
collision or incompatible drift. Preserve the unrelated
`.codex/agents/developer.toml` edit. Inspect registration and filesystem for
`/tmp/agent-worktrees/cad-designs/modular-shoe-rack-stabilizers`.
Only for this exact stale registration with absent directory, remove its
registration without force and verify. Use `git worktree add --detach` at
the recorded SHA, check clean detached HEAD and common Git directory.
Retain only verified same-run recovery state on resume.

Before transfer capture invoking repository identity, path, branch, HEAD,
both exact artifact paths, bytes, SHA-256 digests, index entries and HEAD
presence in the implementation evidence. Both paths are tracked. Copy the
effective pair byte-for-byte, verify and keep the invoking copies until the
first verified delivery-branch commit containing both. Follow K6 for cleanup.
Keep all other implementation work in the linked checkout.

After preservation verify Python 3.11+, Linux WSL x86_64, Linux exclusive
rename support, executable and SHA-256 of the existing FreeCAD 26.3 AppImage
from R/`src/runner.py`. Probe its isolated console, native PartDesign,
Sketcher, Part and mesh interfaces with a 30-second limit and explicit
completion. Missing runtime capability blocks affected work.

#### K1 — Parent freezes dimensions, interfaces and criteria after K0

Create K/`AGENTS.md` with local additions and links to the repository rules,
FreeCAD procedure and K's README validation anchor. Define the acceptance
section of K/`README.md` before modeling. Set K/`.gitignore` to cover local
outputs, staging, caches and logs. Centralize the width and all accessory
dimensions, fit offsets, flex limits, release and print poses in
K/`src/parameters.py`. Derive rack dimensions from R's authoritative
parameters. Default W105, accept finite W100–110 continuously. Keep the
installed references to all five base bodies at their original coordinates.

K/`src/reference.py` loads R's existing parameterized assembly in an isolated
module context for transient inspection. Prevent collisions between the two
projects' Python module names and suppress R's command entry when loading
its builders. Use R's actual native bodies in memory at each width, then
close them without saving. Verify the source identities and named solids,
seats, stack contacts and panel bounds against the approved reference.
Freeze part names, shared local coordinates, installation order, mating
zones, handed transforms, native profile builder and inspection interfaces
before assigning K2. Use K-specific module names or qualified imports.

One editable kit document represents one lower level's four inserts and
brace plus the four clips for the interface above it. Use groups
`RailLocks`, `RearBrace`, `StackClips` and bodies `RailLockFL`, `RailLockFR`,
`RailLockRL`, `RailLockRR`, `RearStabilizer`, `StackClipFL`, `StackClipFR`,
`StackClipRL`, `StackClipRR`. F/R in the first position means front/rear,
L/R in the second means left/right. Include all nine body-named print STLs,
identify identical copies by rigid transform, and give print quantities
for one through five levels. Keep reference levels out of the kit exports.

#### K2 — Three disjoint developer units after K1

Run the following assignments concurrently within capacity. The dimensions
here are reversible CAD starting choices, subject to all SPEC checks. Adjust
only accessory parameters and profiles to achieve fit. Capture final values,
reasons, tolerance sensitivity and release motions. Each component uses
fully constrained local sketches, named dimensions and native pads, pockets
and appropriate edge treatments. Orient lead-ins for the actual approach.

- **K2-D**, K/`src/components/rail_lock.py`. Start with a shallow tongue
  entering the 20.5-wide opening from the outside over the seated head.
  Start at 5.2 height within the 5.5 cavity, with a depth stop inside the
  8-thick frame. Use a removable external spring catch on the existing end
  block and a head-facing bearing pad to limit outward axial play and tilt.
  Provide an exposed release tab. Keep the head seated at Z12, retain the
  4.5 roof and clear the moving grid. Establish retention by positive capture.
- **K2-AB**, K/`src/components/rear_stabilizer.py`. Build a single rigid
  span, two triangular corner webs and rear-entry open grips. Start the
  transverse beam at Y214–224 and Z184–200. Grip the rear posts at two
  separated heights near Z75 and Z125. Provide opposed side faces, lead-ins
  and releasable catches. Keep lower gussets beside the shoe lanes, reserve
  the upper end of each post for the corner clip, and avoid snapping over
  keys from above. Drive span, right grip and reinforcement from native W.
- **K2-C**, K/`src/components/stack_clip.py`. Bridge each shoulder from
  outside after stacking. Use the exposed underside of the lower top tie
  at Z164 and the upper block ledge at Z212 for opposed hooks, with guides
  on both levels. Locate the returns through the existing side openings.
  Start in the front Y8–18 strip and its rear mirror Y192–202, checking
  actual wall stock, sockets and access. Use an externally operable flex
  arm for intentional release. Reserve the upper rail-head and lock zone.
  Keep the inside limits clear of both shoe paths and all floor positions.

Limit initial outside projections to 3 per side, allowing for accumulated
registration travel at W110. Check the actual combined envelope. The brace
must remain one piece. Do not solve interference by shrinking the base,
changing the approved grip zones into shoe obstructions or relying on
deformation of the owner's printed parts.

#### K3 — Integration, inspection and publication

Parent integrates K2 in K/`src/main.py` with a bounded native sizing control,
associative dimensions, meaningful history, groups and visible final tips.
After K1 assign a developer K3-P for K/`src/runner.py` and
K/`scripts/{build,validate}.sh` when capacity permits. Use R's proven isolated
launcher and guarded publication pattern scoped to K. After assembly
integration, assign K3-N to K/`src/validate.py` for native, variation,
export and print checks and K3-F to K/`src/fit_checks.py` for motion,
release and contact checks. Parent owns K/`src/stack_checks.py` for
combinations, envelopes, load cases and integration. Run disjoint ready
units together. Serialize shared writes, imports, CAD execution and all
publication. Require all handoffs before K4.

Use fresh-context bounded assignments with exact paths, verified inputs
and digests, dependencies, permissions, five-minute maximum and one JSON
handoff per unit with identity, status, changes, hashes, checks and gaps.
Split longer work into bounded successors. Children never manage Git,
worktrees, deployment or publication. Parent checks each handoff and reports
numbered checkpoints with actual commit and push state and next work.

#### K4 — Parent validation and release criteria

From K, run in order with no arguments. Unit tests and conventional
test-first phases are excluded.

```sh
bash -n scripts/build.sh
bash -n scripts/validate.sh
./scripts/build.sh
./scripts/validate.sh
```

Build stages only. Validation builds fresh candidates. Use 180 and 600
second total limits respectively, process-group TERM then KILL after 10
seconds, unique private staging, captured stdout, stderr, status, timeout,
explicit marker and verified result. Fail on error, timeout, traceback,
missing evidence or changed inputs. Cache repeated rigid transforms and
contact calculations only where equivalence is demonstrated.

1. **Native and exports.** Require the nine named editable bodies and
   groups, one valid positive solid each, zero sketch freedom, valid named
   constraints, expressions and features. Force recompute after save, close
   and reopen. Repeat independently and compare structural and geometric
   records. Run all applicable checks at W100, W105, W110 and any additional
   configured W. On an unsaved reopened copy drive W to both endpoints and
   back, comparing native geometry and placements with regenerated cases.
   Check the 226/236/246 base widths and the corresponding brace span and
   placements. Reopen nine centered print STLs for identity, bounds, positive
   volume, manifold closure and self-intersection. Match nine STEP solids
   uniquely by geometry and assembly position. Apply U4.1 tolerances with
   no relaxation of the hard limits or intended clearances.
2. **Travel.** Measure first contact in both directions from the same
   seated reference, using actual face gaps, projected stop regions and
   swept solids. Bound all relevant motion up to contact, including
   rotations and accessory play. Check just before and at the stop and
   show that further travel would encounter material. Report free travel
   in mm and angles in degrees, contact locations, separation of bearing
   regions, overlap, residual gaps and captive paths. Exclude contacts
   already touching and tangential to the motion from false zero stops.
   For D measure relative X/Y/Z motion and rocking about seat edges at
   all ends. Require lift below 5 and reduced lateral travel or rotation,
   118 mm² seats, capture and original withdrawal with inserts removed.
   For A/B hold seated rails as reference, move the frame tops together
   and oppositely about the lower joints, checking front and rear witness
   points. Require reduced sway and spread travel with moment restraint
   at both grips. For C measure relative X/Y translation and lift about
   opposing shoulder edges. Require reduced horizontal play and a positive
   catch before any key clears. Prove reductions exceed numerical uncertainty
   using matched bare and fitted cases. Separate rigid free play from
   elastic response. Record unresolved measurements as failures.
3. **Assembly.** Check hand insertion of each lock, simultaneous engagement
   of both brace ends, approach of completed levels and attachment of all
   four clips. Demonstrate reverse release, including accessible finger
   paths with neighboring parts installed. Remove clips before unstacking.
   Preserve panel lift and original rail release after removing the locks.
   Model each flexing catch in relaxed, lead-in, maximum opening, latched
   and release states. Bound the connecting sweep, measure deflection,
   available relief, root section, positive return and retained overlap.
   Reject rigid penetration, blocked access, friction-only retention or a
   required permanent set. Leave actual hand force, strain recovery, creep
   and cycle life to physical observation.
4. **Combined fit.** Cover 1–5 levels, all applicable subsets of the three
   families, partial installation stages and mixed adjacent levels. Reuse
   local checks for identical interfaces with a recorded coverage map and
   conservative cumulative bounds for mixed stacks. Include both travel
   directions, corner extremes and stacked offsets. Measure fitted X/Y
   strictly below 256 on both axes, overall height, top-key projection,
   rear extension and hand access. Verify span Y beyond the rear panel at
   full travel, Z ≥ 182 and Z < 205 locally. Check the upper rear corner
   with all accessories. Repeat U4.3–5 fit and load checks against the
   actual rack, including panel ±0.5 X and ±0.35 Y, bands, ribs, removable
   grid, single and paired footwear paths, 147 opening, shoulder area
   292.625 mm² each, flat feet, 170 pitch and 0.5 tip gaps. Use transformed
   mass centers for all fitted parts. Bound interface-clip mass on either
   adjacent level conservatively. Require strictly positive signed margins
   for every original load case at each support.
5. **Manufacturing.** Use the widest stable face at Z0 per plate. Start
   with brace rear face down, clip and lock broad exterior faces down.
   Apply U4.7 island, growth, contact polygon and P2S checks to each final
   pose, including joins, hooks, overhangs and release features. Inspect
   available profile exclusions, supports, brim and slicer evidence. Stop
   on oversize without scaling or splitting. Report bounding dimensions,
   CAD volume per piece and quantity totals, distinguishing measured slicer
   use from estimates. Preserve indoor PLA and AMS 2 Pro compatibility.
6. **Publication.** Validate only K's exact matched set under
   `models/modular_shoe_rack_stabilizers.FCStd`, `exports/` with the nine
   STLs and `modular_shoe_rack_stabilizers.step`, and
   `reports/validation.json`. Include all K inputs and imported R sources,
   parameters, runtime, commands, environment, revision, dirty hashes,
   output hashes, results, logs and limits. Use locking, identity rechecks,
   exclusive renames, withdrawal verification, report last, installed
   checks, previous-set retention and rollback. In two isolated copies
   inside K staging use a verified complete kit set and complete candidate
   to exercise replacement and U4.8's read-only-baseline failure after
   withdrawal. Verify restored permissions, exact inventories and hashes.
   Check R's source, document, exports and record identities before and
   after execution in both checkouts. Preserve absence where applicable.

#### K5 — Full assurance and guides

Use full assurance because the interacting fits and publication checks
span components. Shoe storage remains the sole business domain. Planning
requires independent readiness review. There is no second interacting domain
for architect review, API/event change for contract review or explicit
contract/security request. Reassess if scope changes.

Follow U5's complete independent code-review wave on the frozen K0–K4
diff including new files, followed by one parent-disposed correction batch
and affected validation. A distinct qa-agent checks the final candidate
against the full trace. Preserve U5's finding, repeat and amendment rules.
After QA one documentation-writer synchronizes root `README.md`, the kit
guide and a short link from R/`README.md`. Cover the entire SPEC A1 item 5,
including the one-insert, four-insert, brace, one-clip and four-clip trial,
comparison of A–D under repeated gentle inputs, release, wear and failure
signs. Document chosen dimensions, adjustments, printed-width selection,
all quantities, fitted envelope, assembly order, build, validation, backup
and recovery, evidence locations and pending GUI, slicer and physical work.
Parent inspects all changed paths, links, claims and whitespace.

#### Requirement-to-delivery trace for A1

| Effective SPEC anchor | Units and outputs | Required evidence |
| --- | --- | --- |
| Original body and A1 purpose, preserved behavior, acceptance 1 | K0–K1, K3-P/N, K4.1/6, K6, pair and K assembly | Base identities, independent native kit, repeat, exports, rollback, scoped PR |
| D and acceptance 2 | K2-D, K3-F, K4.2–3 | Four retained inserts, lift and play comparison, seating and release |
| A/B and acceptance 2 | K2-AB, K3-F, K4.2–4 | Single reinforced brace, grip travel and lever arms, shoe and rear-corner clearance |
| C and acceptance 2 | K2-C, K3-F, K4.2–4 | Four external clips per joint, lift restraint, relative travel and full shoulder bearing |
| Fit and use, envelope, acceptance 3 | K1–K4, stack and fit checks | Independent and combined use, reversibility, widths, sweeps and five-level support cases |
| Acceptance 4 | K3-N, K4.5, K5 guides | Material totals, oriented bounds, bed islands and manufacturing limits |
| Acceptance 5, use limits | K5–K6, guides and report | Staged physical trial, pending observations and owner merge boundary |

#### K6 — Verified PR delivery and recovery

The owner override replaces direct-main integration and the main-checkout
rebuild in U6. Refresh main and verify base, invoking identity, accepted
paths, ignored outputs, pair, clean index and absence of branch collisions
again. Create `feat/modular-shoe-rack-stabilizers` at the detached base
immediately before the first authorized commit. Preserve all bytes. Stage
only the effective pair, K source, scripts, ignore and guidance files and
the two external README changes. Inspect the complete staged diff, new
files and modes, run `git diff --check` and `git diff --cached --check`.
Exclude generated files. Commit using Conventional Commits.

Immediately after the first verified branch commit containing both approved
files and before pushing, verify reachability and blob bytes against the
effective pair. Perform the implement skill's guarded two-path origin cleanup.
Record start, recheck both captured paths together including branch, HEAD,
index and bytes, restore only the matching tracked working copies to their
original main HEAD content, and verify and record both outcomes. Preserve
unrelated work. Stop on mismatch or uncertain retry identity.

Non-force push with tracking to `origin/feat/modular-shoe-rack-stabilizers`.
Verify remote SHA, upstream equality, commit paths and effective artifacts.
Create and verify a single GitHub PR into `main` with the exact branch and
head SHA, scoped summary, checks and evidence limits. Respect branch rules.
Leave merging to the owner. Detach the clean worktree at the verified SHA,
verify the branch is unattached and keep the checkout with its validated
local files. Report the PR URL, SHA, exact model, STL and report paths,
cleanup and outstanding physical evidence. The owner can use those files
before merging.

On a genuine blocker finish independent work and use the implement skill's
safe DRAFT checkpoint and recovery procedure on this delivery branch only.
Retain failed-push commits, evidence and worktree. Verify ancestry, branch
and PR identity before retry. Never force, duplicate a PR, bypass protection
or push to main. Completion requires all modeled acceptance evidence,
assurance and guides, local kit publication, verified branch and PR, safe
origin cleanup and detachment. Physical wobble reduction requires the
separate owner trial.

#### A1 planning assurance

On 2026-12-24 the independent plan-readiness-reviewer checked the effective
draft (SHA-256 `478a288773a0747994781ac0cfc07a6354c86d6eed696fea910e2c74e6cad9d8`)
against the approved effective SPEC, repository rules and FreeCAD procedure.
The review covered K0–K6, trace, dependencies, ownership, preservation,
validation, assurance, the owner-selected PR route and cleanup. The reviewer
reported no outstanding findings. The parent verified the branch observations,
original artifact bodies and relative links. Geometry, travel, runtime budgets
and physical performance still require their respective checks.

### Approval record

On 2026-12-24 the owner replied “approve” to the complete effective PLAN
through `PLAN-modular-shoe-rack-grid-floor-A1` for the approved
`SPEC-modular-shoe-rack-grid-floor-A1`. Approval covers K0–K6, including
the separate FreeCAD kit, full assurance and delivery by pull request
from `feat/modular-shoe-rack-stabilizers` into `main` for the owner to merge.
Presented file SHA-256
`176884c98519956b1b2136d17e106f5c104739c29ddb026eb6dd0d49f0696b7c`.


## Amendment 2 — 2026-12-24 — Integrate the stabilizers into the modular shoe rack project

- Amendment ID: PLAN-modular-shoe-rack-grid-floor-A2
- Previous version: PLAN-modular-shoe-rack-grid-floor-A1, effective file SHA-256 `30b1c29c6da7f817aecbc5040acfb22819f8985a5b91ba5bcea6a895580c8be3`.
- Approval: Approved on 2026-12-24
- Request and purpose: Implement approved [SPEC A2](SPEC-modular-shoe-rack-grid-floor.md#amendment-2--2026-12-24--integrate-the-stabilizers-into-the-modular-shoe-rack-project), SHA-256 `243a17017fc549f600b396111e34c58eb96e815b2f224f9cf06eb349766e3792`, on the existing PR #2. GitHub reported it open and ready for review at checkpoint `6294a43` during A2 planning.

### Changes against the previous version

| Section | Before | After | Reason |
| --- | --- | --- | --- |
| K0–K3 and K5 | Sibling accessory project | Accessory component builders under rack `src/components/`, with namespaced support code under rack `src/stabilizers/` and one project guide. Remove the sibling project from the tracked tree. | One modular shoe rack project owns both configurations. |
| K3–K4 and K6 | Independent commands and output roots | Shared rack scripts select the optional configuration explicitly. Its installed output set is scoped to `artifacts/stabilizers/` inside the rack project. | Preserve base paths, existing provenance and the five-base-STL contract. |
| K0 and K6 | Create a feature branch and PR | Resume PR #2 on its existing branch, transfer the effective pair and publish by non-force update. | Preserve prior draft work and review history. |

### Preserved behavior and impact

Retain A1 component geometry, names, native editability, width ranges, fit and
manufacturing limits, and physical trial. Keep separate native documents so
optional kit generation never regenerates the owner's existing editable rack.
No-argument rack scripts keep their established command and output contracts.
The accessory selection is `./scripts/build.sh --stabilizers` or
`./scripts/validate.sh --stabilizers`. Keep rack `staging/`, `logs/`
and a shared project lock. Accessory output directories within
`artifacts/stabilizers/` are `models/`, `exports/` and `reports/`,
using existing accessory filenames. Preserve original build provenance and
record new output identities separately. Track source and guides only.

#### I0 — Continue the verified draft

Parent refreshes `origin/feat/modular-shoe-rack-stabilizers` explicitly,
confirms open PR #2 into `main`, and verifies that the remote branch
equals or descends from checkpoint `6294a43730c1722cebee5a376b5664a4fac01355`
without conflicting changes. Verify local branch equality, clean tracked state,
attachment and exact retained worktree
`/tmp/agent-worktrees/cad-designs/modular-shoe-rack-stabilizers` before
reattaching by the published-checkpoint recovery procedure. Preserve ignored
evidence. Capture and transfer both approved artifacts byte-for-byte, with
invoking identity, HEAD and index checks. Apply the preservation gate to both
installed configurations and record hashes or verified absence before source
changes. Missing provenance or independent edits require the owner's
keep/discard decision.

#### I1 — Integration and publication isolation

The parent owns the rack scripts, runners and artifact dispatch contract. Route
the explicit flag to the accessory runner, preserving base options and exit
semantics. Both modes lock the same project before inventory and publication
checks. Each recognizes the two exact published native document paths and the
private staging root, rejects unexpected documents, and independently verifies
every applicable installed set against its own report, including absent versus
partial sets. Do not blanket-exclude the accessory output tree from discovery.
Keep separate publication transactions and compare the other configuration's
identity and inventory before and after each run. Preserve exclusive rename,
report-last installation, backup and rollback. Include both configurations'
contributing source identities in their applicable reports without making an
accessory-only code change invalidate the base's recorded build provenance.

Assign one developer the three component moves and kit support modules and
another the project runners, flags and ignore rules after freezing the import
and output interfaces. Limit assignments to five minutes with correlated
handoffs. The parent integrates them, serializes CAD and publication and checks
all moved imports. Use explicit package imports for accessory modules, and
load the existing rack builders without allowing command-entry or import-name
collisions. Preserve geometry and output IDs. Remove obsolete tracked sibling
paths only. Preserve historical ignored staged files and identify their origin.

#### I2 — Revalidate and assure

Use the repository FreeCAD procedure and K4 budgets, checked against the
same pinned runtime. Run `bash -n` on both scripts, base build and validation
without flags in the isolated checkout, then accessory build and validation
with the flag. Capture each run's source/output hashes and scope. Check both
run orders and coexistence with a validated base set; exercise absence,
partial inventories and unexpected native document detection in controlled
isolated copies. After a validated accessory set exists, check the base with
both sets installed and perform the isolated replacement and rollback
exercises for the accessory set. Verify before/after hashes of the opposite
configuration, and never fabricate a passing accessory report. Where an
acceptance dependency blocks an exercise, record the missing evidence and
retain DRAFT. Re-run affected native save/reopen, width, exports, fit, stack,
release and manufacturing checks with the moved source. Resolve applicable
K4 coupled-motion gaps before final acceptance. Unit tests and test-first
remain excluded.

Full independent code review and QA cover the integrated change, followed by
the documentation writer. Apply the accepted correction batch and affected
checks. This is one shoe-storage domain. There is no API/event change, added
contract review or requested security review. Update the rack guide and
project index for integrated paths, commands, evidence limits and A1 trial.
Inspect changed paths and relative links, and run both Git whitespace checks
when staged.

#### I3 — Deliver on existing PR #2

Commit only accepted tracked changes and the effective pair on
`feat/modular-shoe-rack-stabilizers`. Verify blob identity and perform the
guarded two-path origin cleanup before pushing, using the current capture
rather than the prior A1 cleanup record. If the candidate remains incomplete, return the existing PR to Draft before pushing the update. Approval of A2 authorizes that state change on PR #2. Non-force push the same branch and
verify the PR base, head, remote SHA, upstream equality and draft state as
applicable. For DRAFT recovery keep the linked checkout detached at the
published commit with staged evidence, consistent with the earlier checkpoint.
Keep merging with the owner. Successful final acceptance requires all
modeled checks, both-configuration coexistence and recovery evidence,
completed assurance and guides, and verified delivery. Physical observations
remain separately identified.

#### Requirement-to-delivery trace

| Requirement | Unit and owner | Evidence |
| --- | --- | --- |
| A2 project scope and guide | I1 and I2, developer and writer | Component source in rack project, sibling tracked tree removed, guide produces usable commands |
| A2 separate output identities and default compatibility | I0–I2, parent and runner developer | Preserved model hashes, exact inventories and coexistence, opposite-set identity, rollback |
| A1 acceptance 1–5 | I1–I2, parent and assurance roles | Original fit, native, export, manufacturing and trial criteria and recorded evidence at the integrated paths |
| Existing PR and owner-merge boundary | I0 and I3, parent | Effective pair, verified non-force update, cleanup and precise DRAFT/final state |

### Planning assurance

Independent readiness review A2-READINESS covered scope, preservation,
validation, sequencing and checkpoint recovery. It found that requiring an
already-Draft PR would block the verified open PR #2. The parent corrected
I0 and I3 to preserve the existing PR and explicitly authorize returning it
to Draft for incomplete delivery. The reviewer verified that disposition
against revision SHA-256
`2ac858e2b5a91ffa04967d3bf2d4509522e9eea95273fac5aac35b9b95234449`
and reported no further issues within the revision review.

### Approval record

The owner replied “approve” on 2026-12-24 to the complete effective PLAN
through A2, including the existing PR delivery and Draft recovery boundary.
Presented SHA-256 `1d2d14b54fd5a6e8d574fc0d3b11461e33abe64ef9d315165fd42020ab6f8251`.
