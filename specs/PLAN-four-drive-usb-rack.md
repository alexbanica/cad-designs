# FreeCAD modular four-drive USB rack

Status: Approved

Approval: On 2026-12-30 the user replied “approve” to the complete
implementation plan presented at Checkpoint 03.

Date: 2026-12-30

## Authority and scope

Implement the [approved SPEC](SPEC-four-drive-usb-rack.md), SHA-256
`5c84de03fa1535d0b69573e655384d64e9236869eb0e5a754d73fbee7996da4d`.
The new project combines a standalone rack, interchangeable clip pair and
detachable four-piece bridge. Retain the common wall, device poses and all
specified dimensions. Use [root instructions](../AGENTS.md) and the
[FreeCAD procedure](../docs/agents/freecad-validation.md). Restrict research
to these contracts, local runtime interfaces, direct dependencies and
reproducible failures. The concept drawing conveys intent. The SPEC governs
geometry. Exclude changes to other designs, shared tooling and printer operation.

## U0 — Entry and workspace

Parent owns Git, the approved pair, orchestration, integration, acceptance and
delivery. The invoking checkout is `/home/alexbanica/workspace/cad-designs`
on existing `main`, tracking `origin/main`. Local and remote main were
`3d7e472eed77b2939cb4083a3a3fe382a40b1965` during planning. This is an
observation. At entry run `git fetch origin +refs/heads/main:refs/remotes/origin/main`,
verify remote identity, upstream and matching local tip, and record the
refreshed SHA. Stop on divergence, unrelated staged work or overlapping edits.
Inspect all path states including untracked and ignored project outputs.

Use `/tmp/agent-worktrees/cad-designs/four-drive-usb-rack` for detached
development. If only this exact registration exists with its directory
absent, use non-forced `git worktree remove` on that path, verify absence
and recreate. Create via `git worktree add --detach /tmp/agent-worktrees/cad-designs/four-drive-usb-rack origin/main`.
Verify common Git directory, detached SHA and clean state. Resume only a
proven retained run with matching identity, base, pair and inventoried work.
Preserve and stop on ambiguous, dirty foreign or conflicting state.
Capture invoking HEAD, branch, index entries, bytes and SHA-256 for both
approved paths. Copy and byte-verify them into the detached tree before
assignments. Retain the originals for same-main integration. No separate
delivery branch, origin artifact cleanup or PR applies.

Let P mean `designs/four_drive_usb_rack/` in each checkout. Inspect both
project locations and any local instructions. Run the document preservation
gate below before implementation, amendment, rebuild and final publication.
The project was absent at planning. Preserve unrelated work throughout.

## Work units and dependencies

Run U0 → U1 → U2 → U3 → U4 → U5 → U6. Within a wave dispatch independent
developer units in parallel up to capacity. All relative source paths below
are under P unless explicitly rooted. Parent freezes shared inputs before
each wave and serializes changes to them, all CAD runs, checks and integration.
Use fresh-context bounded assignments with exact ownership, effective hashes,
prerequisites, relevant evidence and the installed JSON handoff contract.
Aim for three minutes per child, interrupt at five minutes. Preserve verified
work and split only unfinished scope into bounded successors. Children never
manage Git, deliver or run concurrent CAD jobs. Verify each handoff and
integrated outcome before dependents start. Report numbered checkpoints,
remaining work, next dependency, commit and push state without pausing.

### U1 — Shared dimensions and execution contract

Parent owns `src/parameters.py`, project `.gitignore` and initial
`README.md` acceptance section. Write the command and acceptance contract
below before geometry. Ignore project models, exports, reports, staging,
logs, native backups and Python caches. Preserve project-local outputs.
Verify the executable and environment in the runtime section.

Centralize the SPEC tables, chosen tolerances, device envelopes, assembly
transforms, mating profiles and print orientations. Use mm, X across, Y
rearward, Z up. Rack underside is local Z0, its floor Z3. In the raised
pose translate it to shelf Z165. Keep the rack center at X56.25, Y54.7.
Derive all mating coordinates from shared parameters. Put the bridge inner
faces at X −3 and 115.5, the top bars over Y 0–14 and 95.4–109.4 at
Z155–165. Derive lower-device locations from their shared center and gap.
Check the arithmetic against the SPEC before freezing the module contracts.

Support centered lengths 105, 95 and 85 for the 9 × 30 section and 85
for the 8 × 32 section. Keep the other nominal dimensions fixed for
qualification. Expose named source dimensions for future edits, reject
nonfinite, unsupported or incompatible selections before publication and
document recalibration for changes beyond the qualified cases.

### U2 — Common native features and bounded runner

- **U2a, developer** owns `src/components/features.py`. Supply reusable
  constrained Sketcher profiles, datums, pads, pockets and root rounds with
  stable names, explicit placements and named driving constraints. Use
  native expressions for repeated dimensions. Avoid fragile face numbering.
  Return interfaces for creating features in a supplied body. Parent checks
  the call signatures, closure and solver strategy before U3.
- **U2b, developer** owns `scripts/build.sh`, `scripts/validate.sh` and
  `src/runner.py`. Implement the bounded console and preservation contract,
  delegating matched-set publication to U2c. Use executable Bash entry points
  resolving P from their location and `python3 -B src/runner.py` with the
  selected action. Check both with `bash -n` separately.
- **U2c, developer** owns `src/publication.py`. Implement project locking,
  preflight, input and output inventories, candidate verification, rollback
  and provenance below. Parent supplies U2b/U2c the same run paths and
  interface before dispatch. Inspect failure and concurrent-change paths.

### U3 — Mechanical components

Each developer owns the named module and its component checks, consumes
U1/U2a and returns native bodies in local coordinates plus named interface
references. Parent verifies source contracts and integrates in U4. Use
the following reversible geometry defaults. Preserve every specified fit
and motion through any local adjustment.

- **U3a, developer** owns `src/components/rack.py` and `src/rack_checks.py`.
  Pad the flat base, shared wall, rear stop and two sets of five guides.
  Join the front guides continuously to the wall. Form a raised transverse
  dovetail in Y 0–10 with sloped flanks and open ends. Cut three mirrored
  positive index seats per side at 5 pitch. Derive seat origins from the
  Acer hook positions. Check the continuous base, wall joins, openings,
  guide locations, usable rail length, horizontal capture and device paths.
- **U3b, developer** owns `src/components/clips.py` and `src/clip_checks.py`.
  Build handed sliding shoes with matching dovetail grooves and an accessible
  sprung indexing tooth on each shoe. Separate its release motion from the
  forward flex of the hub arm. Connect each stop to its shoe outboard of
  the hub. Derive arm, root round, nose, lead-in and catch from the selected
  section. Preserve the floor seat. Check seating, adjustment, detents and
  hook paths with the actual rack through the integrated checks below.
- **U3c, developer** owns `src/components/bridge.py` and `src/bridge_checks.py`.
  Build two flat-sided open frames with broad feet, uprights and top rails.
  Use keyed drop-in crossbar ends, shoulder seats and releasable retaining
  teeth accessible from outside. Include bearing faces resisting frame shear.
  Put side catches on the top rails between Y40.8 and 90.4, reaching
  across the 3 side gap to capture the exposed base edge. Locate X with
  side cheeks and Y with end abutments clear of the sliding clips. Keep
  the 138.5 width and shelf Z155 clearance over the lower devices. Check
  support, interlocks, insertion, release, openings and static balance.

Start with 0.25 per sliding face, 0.30 per demountable joint flank, 1.0
positive catch engagement and 1.0 outside root radius where the SPEC
leaves dimensions open. Locate the functional faces at the specified nominal
seats. Keep these allowances distinct from device clearances. Resolve
intersections, inadequate engagement and inaccessible releases in U4.
Record final choices in source and the project README.

### U4 — Integration and development validation

Parent owns `src/main.py` and `src/validate.py`, the shared assembly,
geometry and swept-clearance utilities, console dispatch, exports and
integration fixes. Group `Rack`, `ClipLeft`, `ClipRight`, `FrameLeft`,
`FrameRight`, `BarFront` and `BarRear` by function in one native document.
Show the raised assembly with Acer clips by default. Check standalone by
rigid placement of the rack and clips without the bridge. Use temporary
device solids for checks only. Run all commands and criteria below.
Before freezing the integrated diff, parent completes the working project
README, local AGENTS and root README link covering the U5 documentation
requirements. Include those files in the code and QA review boundary.

## Runtime, preservation and outputs

Use WSL Linux x86_64, Python 3.11+ for the runner, and the executable
`~/.local/opt/freecad/26.3/FreeCAD_26.3-Linux-x86_64.AppImage`, observed
SHA-256 `e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`.
Follow the console pattern in the repository's
`designs/modular_shoe_rack/src/runner.py` without a runtime dependency.
After preservation preflight verify the actual Linux version, available
space and console support via a bounded private `-c` bootstrap reporting
`FreeCAD.Version()` and imports of Part, Sketcher, PartDesign and Mesh.
Use `APPIMAGE_EXTRACT_AND_RUN=1`, offscreen Qt, private temporary/config
directories and a uniquely named staged Python entry with closed stdin.
Record invocation, runtime identity, relevant nonsecret environment, logs,
exit and timeout status. Require version 26.3 and explicit structured
completion, reject traceback, invalid result or nonzero exit. Runtime
installation or system changes require separate permission.

From P run these entry points serially.

1. `./scripts/build.sh` stages the default native assembly and exports,
   with a 300 s total budget. `./scripts/build.sh --alternate-clips`
   independently stages the alternate pair and its exports within the same
   per-command budget. Both are candidate-only builds.
2. `./scripts/validate.sh` builds fresh isolated baseline, repeat and
   alternate candidates, runs the ordered checks and publishes only the
   verified default set. Budget 900 s total including execution and checking.
   Parent owns these long runs. Poll within 60 s. Each runner rejects
   other arguments, terminates its process group on timeout or interruption
   with TERM then KILL after 10 s, and fails closed with nonzero status.

Use exclusive project locking. Isolate runs in `staging/<run>/` and
`logs/<run>/`. Publish `models/FourDriveRack.FCStd`,
`exports/<body>.stl` for distinct pieces with a body-to-file quantity map,
`exports/FourDriveRack.step` and `reports/validation.json`. Keep alternate
files in identified staging. The report binds source revision, hashes of
all contributing sources, dependencies, effective parameters, runtime,
invocations and outputs including the native file to criteria, results,
repeat/variant comparisons, log locations and pending observations.

Compare existing native bytes to the last validated record before any work.
Never infer equivalence from dates. On uncertain provenance or edited models
pause affected work for the user's keep/discard decision. Preserve kept files,
reconcile chosen edits into Python and validate a separate candidate before
replacement. Recheck source and output inventories under lock immediately
before publication. Protect prior valid sets with retained backups and
recoverable transaction state, install the report last, verify hashes and
restore the prior set on failure. Detect interrupted runs before reuse.
Preserve conflicting changes and stop on ambiguous recovery.

## Modeled acceptance and evidence

Apply the shared procedure in order. Unit tests and conventional test-first
phases are prohibited. Use bounded CAD and export inspection.

1. Recompute and inspect each required native feature, Tip, editable history
   and sketch. Require zero solver conflicts, redundancies or remaining
   degrees of freedom and one non-null valid connected positive-volume solid
   per body. Save, close, reopen and repeat all native and dimension checks.
   Compare measured boundaries and placements to the SPEC, including both
   tables of geometry and the hardware envelopes. Use 0.01 mm for analytic
   dimensional comparisons, below the smallest functional clearance. Check
   positive overlaps and reject unintended penetrations above 0.000001 mm³
   Boolean noise. Never round a deficient minimum clearance up to pass.
2. Inspect each STL as a closed oriented single connected mesh in its bed
   pose, Z minimum zero. Use 0.05 mm linear tessellation deflection and
   0.10 mm bounds budget for mesh approximation. Compare volume to native
   within 1% and inspect small locks and undercuts. Reimport assembly STEP
   and check all seven solids, placements and bounds. Compare repeat builds
   by body and feature structure, solver state, dimensions, poses, joint
   clearances and per-body volumes within 0.001% relative. Reapply applicable
   checks to the independent alternate pair and its fit on the default rail.
3. Use actual faces, section distances, interference volumes and swept
   envelopes through complete straight travel, with intended contacts
   distinguished from collisions. Verify independent vertical extraction
   of each drive, both rack modes, all three hub lengths, alternate clips,
   both shoe paths with the opposite shoe locked, hub insertion and release
   with drives seated. Verify tooth engagement, withdrawal obstruction when
   locked and clearance when released. Check both extremes of device play,
   the SPEC hook overlaps, at least 1.6 forward arm travel and return space.
   Use isolated flexure envelopes at rest and required deflection, accounting
   for root restraint and intermediate sweeps. Record required travel and
   bending direction for each latch. Geometric checks establish kinematics
   only. Inspect overhead openings, end approaches and rear cable exits.
   Report available plug space and check illustrative centered 16 wide ×
   12 deep plug bodies at equal spacing within the open span as an assumption,
   with actual plug spacing and bend requirements pending.
4. Inspect bridge assembly order and unlocked reverse motions, bearing
   contact, keyed engagement against each blocked movement, rack capture
   and vertical release with clips installed. Verify both lower envelopes,
   air prism through Z155, independent front withdrawal with upper rack
   installed, open sides and cable access. Report minimum gaps. Check
   coplanar supports and positive projected mass-center margins to the
   support polygon in both modes, including bare bridge, empty rack, four
   drives and either outer bay alone. Use uniform nominal plastic density
   1.25 g/cm³, 260 g per portable drive and 45 g hub at envelope centers as
   modeling assumptions. Include printed parts by volume and exclude desktop
   drive mass. Record limitations for infill, dynamic forces and cable loads.
5. Use single-material PETG as the reversible printing default. Place the
   rack base down, frames on broad sides, bars on broad bearing faces and
   clips on stable side faces favoring in-plane arm flexure. Adjust to the
   broadest stable supported face after inspecting tongues and locks. Check
   individual plate bounds including available manufacturing additions and
   profile exclusions against 256 per axis. Identify every separate first
   contact, area, shape, narrow dimensions, necks and local support polygon.
   Inspect sections at Z0, 0.2, 0.4, 1.0 and around each join until substantial
   support, including local growth and balance. Require continuous rack bed
   contact. Resolve fragile starts and inaccessible overhangs without fusing
   gaps. Report active slicer evidence if available. Track GUI, Windows,
   slicer fit, adhesion, retention cycles, real loads, cooling, shelf fit,
   cabling and electrical operation separately from modeled delivery.

## U5 — Assurance and documentation

Full assurance applies to coupled mechanical interfaces and generated document
provenance. This is one business domain, physical storage of external drives.
Rack, bridge, clip geometry and checks implement the same fit and access
requirements. Independent plan readiness applies. No interacting business
domains trigger architect review. No API/event changes or explicit contract
or security review request trigger those specialist reviews.

Freeze integrated diff including new files, baseline and pair digests,
trace, dependencies and actual checks. Assign one independent read-only
code-reviewer wave covering the whole change. Parent resolves findings,
applies one consolidated accepted batch and reruns affected checks.
Assign qa-agent a final independent read-only pass against the complete
trace, native and exported evidence, motion and clearance results, staged
publication and all three working documentation files. Compare their actual
commands, setup instructions, links and limits to observed behavior.
Parent handles long validation runs.
Record evidence, severity, impact, benefit, recommendation and amendment
class. Repeat the cycle only for confirmed acceptance/check failure,
regression, incompatibility, high/critical security defect or blocked behavior
whose correction benefit exceeds impact. Follow active implement amendment
rules for changed requirements or methods. Keep the preservation gate.

After QA settles, documentation-writer once owns final synchronization of
P's `README.md` and `AGENTS.md` and the repository `README.md` project link.
Cover both setups, exact dimensions and assumptions, commands and failure
semantics, publication, print quantities and orientation, joint sequence,
hub variants and release, material limitations and evidence gaps. Keep
agent additions local with links to root, procedure and project validation.
Parent checks the post-QA documentation diff against the reviewed files,
including links, paths, command agreement and evidence limits. Keep final
synchronization editorial. A semantic mismatch stops the writer for parent
disposition under the correction criteria above. Recheck any affected
evidence before delivery.

### Planning assurance

On 2026-12-30 the independent plan-readiness-reviewer checked the complete
approved SPEC and proposed PLAN against the FreeCAD procedure, including
handoff, ownership, trace, validation and delivery. The initial review found
one coverage gap in documentation timing. U4 now supplies all three working
documents for independent review and QA. U5 retains the required final
documentation-writer pass after QA and assigns parent verification of its diff.
An independent rereview of the corrected plan against the approved SPEC,
repository rules and validation procedure confirmed the timing fix and
reported no outstanding findings.

## Requirement-to-delivery trace

Unit paths above define ownership. Acceptance references count bullets
under the SPEC's Deliverables and acceptance heading from one.

| SPEC anchor | Units and paths | Evidence |
| --- | --- | --- |
| Purpose and scope, Hardware reference dimensions | U0–U1 pair, parameters, U5 READMEs | New FreeCAD scope, supplied identities, published axes and assumptions |
| Rack behavior table and extraction paragraph | U3a rack and checks, U4 assembly | Floor, guide sections, four fit and motion checks in both poses |
| Interchangeable hub clips, all five bullets | U3a rail, U3b clips and checks, U4 validation | Seat, hook travel, access, independent lock and release sweeps |
| Adapting to other hubs, both paragraphs | U1 parameters, U2b runner, U3b and U4 | Three indexes, independent alternate pair and unchanged mating geometry |
| Detachable bridge table, steps 1–3 and limits | U3c bridge and checks, U4, U5 README | Load path, joints, clearance, independent withdrawal and disassembly |
| Acceptance 1–2 | U2 features, runner and publication, U4, U6 | Seven bodies, reopen, exports, variation, repeat and matched hashes |
| Acceptance 3–4 | U3a–c checks, U4 validation | Dimensions, worst-case interfaces, air gap, static support margins |
| Acceptance 5 | U4 print transforms and report, U5 docs | Individual P2S poses, islands, separate pending evidence |
| Acceptance 6 | U1, U5 documentation, U6 | Usage, validation, print list, setup and verified links |

## U6 — Reconciliation and Definition of Done

Parent inspects tracked, untracked, staged, ignored and deleted paths in
both checkouts. Run `git diff --check`, inspect new files and run
`git diff --cached --check` after staging. Reconcile only the two effective
artifacts, project source, scripts, ignore file and documentation. Verify
the refreshed remote and local main still match the development base and
the invoking paths match capture. Transfer accepted paths and modes to
invoking main with byte checks, preserving original approved files. Stop
on drift or conflict. Inspect the complete staged diff, filenames, modes,
pair hashes and exclusion of generated files.

Run final `./scripts/validate.sh` in invoking P against the integrated
source after preservation preflight. Verify the matched local baseline,
native model, exports, logs and provenance remain accessible there. Run
the alternate build there too and retain its staged evidence. Recheck Git
and source inventories. Commit the complete accepted change on local
`main`, then non-force `git push origin main`. Verify configured upstream,
fresh remote SHA, accepted tree and pair blobs, and clean accepted paths.
Preserve unique QA evidence under ignored project logs and verify inventories
before restoring only known transferred scratch copies to their original
detached state. Remove the verified clean temporary worktree without force
after remote verification. Preserve ambiguous work and report incomplete
disposition.

Done requires full modeled checks, assurance, documentation, verified local
outputs and accepted Git delivery through origin/main. Checkpoints are
intermediate. On a concrete blocker finish safe independent work and retain
the exact workspace, SHA, pair, evidence and unmet criteria as DRAFT.
Main-only accepted delivery precludes pushing partial checkpoints. For a
failed push retain the local commit and verify identity, remote ancestry
and recovery evidence before retrying. Never overwrite unrelated changes
or publish to a fallback branch.

## Amendment 1 — 2026-12-30 — Long-edge drive rack and five-body publication

- Amendment ID: PLAN-four-drive-usb-rack-A1
- Previous version: Original approved PLAN at `4478b40bf4c55b22948b8389c3aaa844aeb804d6`, SHA-256 `ba1593f05268825004cb1f41f380cf9643702435367d6e6a5a7c77f14140a30f`
- Approval: Approved on 2026-12-30
- Request and purpose: Implement the owner's hub removal and independently reversible drive poses under the [approved SPEC](SPEC-four-drive-usb-rack.md) including SPEC-four-drive-usb-rack-A1. Replace the original SPEC digest above with the effective approved SHA-256 `144f85bcb03599d89e90862cfa0caa73cfb6015ec1e5f2c717666c6371cb45a1`.

### Changes against the previous version

| Section / requirement | Before | After | Reason |
| --- | --- | --- | --- |
| U0 and U6 | New project and incoming untracked pair | Modify the tracked project and pair on the refreshed main baseline. Preserve the existing validated assembly through replacement. | The original design has been delivered. |
| U1–U3 | Seven bodies, vertical devices, adjustable hub hardware and 109.4 floor depth | Five bodies, four long-edge seats, low corner restraints and bridge geometry for 122.9 depth. Delete the two clip modules. | Support the full length and leave both USB approaches clear. |
| U4 and modeled acceptance | Hub profiles, locks, top plugs, hub mass and clip replacement | Check both end approaches, seating, removal, bridge retention and balance without hub mass. Vary only the guide height. | Match the revised mechanical interfaces. |
| Runtime and outputs | Alternate clip build and nine generated files per candidate | Reject the retired option. Stage five STLs, native and STEP per case. Accept the exact prior inventory only for preservation and recovery. | Avoid stale active clip files and loss of validated work. |
| U5–U6 and trace | Original documentation, original review evidence and alternate clip rerun | Review the entire effective revision, update usage and acceptance, verify the migration in the invoking checkout and retain the prior set. | Deliver a usable matched set on main. |

### Preserved behavior and impact

This amendment supersedes the original work assignments and feature-specific
checks below their respective headings. Retain the original U0–U6 order,
execution budgets, numerical tolerances, operating environment, shared
procedures, preservation, validation order, delegation limits, checkpoint
and delivery safeguards unless explicitly changed below. Use only the
approved pair, applicable instructions, current project, direct dependencies
and deterministic failures. Preserve other designs, historical runs and
shared procedures. No printer operation, installs or system configuration.
All dimensions are in mm. P still denotes `designs/four_drive_usb_rack/`.

#### U0 — Entry and preservation

Parent verifies the effective approvals and file hashes, then applies the
original U0 refresh and matching-tip checks. At planning the invoking
`/home/alexbanica/workspace/cad-designs` is on `main` at
`4478b40bf4c55b22948b8389c3aaa844aeb804d6`. This is an observation.
Use refreshed `origin/main` and the original clean detached worktree path
`/tmp/agent-worktrees/cad-designs/four-drive-usb-rack`. Both files under
`specs/` are now tracked. Verify the detached copies initially match HEAD,
then transfer the approved working bytes and compare both digests. Preserve
the invoking originals for same-main integration. No separate branch,
origin artifact cleanup or PR.

Before any source work and again before integration, rebuild or replacement,
verify both project locations, ignored outputs, transaction state and native
provenance under the repository rules. During planning the invoking native
SHA-256 was `2aa3c8c0235ef22c52eafd5c82956daeaa9199e0635b3503905915529bfbc9f2`
and all nine installed files matched the validated report. Recheck live.
An independent change, unverified native file or ambiguous recovery requires
preservation and the owner's keep/discard decision as applicable. Never
delete old exports to clear a preflight error. In the clean worktree stage
an isolated byte-verified copy of the validated prior active models, exports
and matching report from the invoking project for the transition check.
Keep the originals in place. If no prior set exists anywhere, use a fresh
installation and report the unavailable transition evidence. A previously
observed set disappearing unexpectedly is a conflict.

#### U1 — Shared inputs

Parent updates the validation contract in P's README before geometry,
then owns `src/parameters.py` and `src/geometry.py`. Freeze the input
and checker interfaces before delegation. Retain the native features,
print inspection helpers, shell entry points and ignore rules unless an
integration correction is necessary. Limit project instructions about hub
families to the historical design superseded by SPEC A1.

- Replace all hub inputs with the A1 drive pose, stops, USB approach and
  guide-height choices. Retain bridge allowances and the five named body
  print normals by name. Use 20.9 × 115.3 × 80 envelopes, 22.5 × 116.9
  clear bays, 28 pitch and a 112.5 × 122.9 × 3 floor. Derive centered
  placements and ±0.8 horizontal excursions in both axes.
- Use `baseline` and `repeat` at 50 and validation-only `guide45` at 45.
  Pass the selected height explicitly through assembly, rack generation
  and inspection. Reject unsupported and nonfinite values. Keep the
  default fixed at 50. Remove obsolete qualified profiles and hub mass.
- Derive the frame, bar and lower-device transforms from X56.25, Y61.45.
  Preserve the 160 feet, 138.5 width, 118.5 inner opening, 155 underside
  and 165 support plane. Rack-local Z0 is the underside. Only the rack
  moves up 165 in the native raised assembly.

#### U2 — Bounded execution and migration

Run U2b and U2c as disjoint parallel developer assignments after U1.
The existing U2a feature helper needs no new implementation. Parent
verifies both contracts before U3.

- **U2b** owns `src/runner.py` and the two shell scripts if needed.
  Keep the private, bounded FreeCAD 26.3 console contract. Accept only
  argument-free `./scripts/build.sh` (baseline staged only, 300 s) and
  `./scripts/validate.sh` (baseline, repeat and guide45, 900 s total).
  Reject any other arguments with nonzero status before console dispatch
  or publication. Remove the alternate action, budget, help and result
  expectations. Require structured completion for the selected cases.
- **U2c** owns `src/publication.py`. The current inventory is exactly
  `models/FourDriveRack.FCStd`, `exports/FourDriveRack.step` and one
  `exports/<body>.stl` for each of Rack, FrameLeft, FrameRight, BarFront
  and BarRear. For an installed predecessor only, recognize that set plus
  `exports/ClipLeft.stl` and `exports/ClipRight.stl`. Require the validated
  report to match the entire actual inventory and every hash. Reject mixed,
  partial, changed or unexpected files. Keep fresh empty installation
  support. Every new case must have the current seven files and no extras.
  Preserve locking, preflight, source and output rechecks, no-replace
  operations, journal and rollback. Move the entire old set and report
  into the retained run backup. Verify backup hashes, install only the
  baseline with its report last, and verify the installed set. Recovery
  must handle either prior inventory without losing a concurrent edit.
  Keep old staging and logs, including earlier clip variants.

#### U3 — Mechanical work

Run the following disjoint developer units in parallel against frozen U1–U2
inputs. Use the existing native constrained profile and pad helpers.
Parent owns U3b retirement of `src/components/clips.py` and
`src/clip_checks.py` and removes all dependent dispatch in U4. No replacement
hub geometry, locks or external device models enter the assembly.

- **U3a** owns `src/components/rack.py` and `src/rack_checks.py`. Replace
  transverse walls, rail and seats with ten guides and sixteen integral
  3 × 3 × 3 corner stops. Use the exact A1 guide and stop intervals and
  the 3 outer and 5.5 shared thicknesses. Inspect actual material and
  clearance sections, full floor contact, 84.9 open guide span, both end
  apertures, device travel and plug approaches as specified below.
- **U3c** owns `src/components/bridge.py` and `src/bridge_checks.py`.
  Reposition the frame span, sockets, keys, shoulders and bearing bars
  at Y0–14 and Y108.9–122.9. The original front cheek formula would now
  intersect a bar. Place the 6-deep cheek pairs at Y23–29 and Y93.9–99.9,
  with the 10-deep catches centered on Y61.45. Keep end locators 2.7
  above the bearing plane and retain the 0.25 locator play, 0.30 joint
  allowance, 1 engagement and 1.3 release travels. These layout defaults
  may be adjusted within the approved open spans if needed for clearance.
  Remove hub and shoe paths and masses. Keep complete locked, released,
  lower-drive access and support checks on the resized bridge.

#### U4 — Integration and validation

Parent owns `src/main.py`, `src/validate.py`, integration corrections
and working documentation. Use explicit rack and bridge identities in
grouping and transforms. Eliminate seven-body indexing, hub imports,
clip checks and variants. Bind each case's effective parameters, structure,
native and export measurements, paths, comparisons, limits and file hashes
to the report. Apply the original ordered checks with these replacements.

1. Verify native history, zero sketch freedom, valid tips, one connected
   positive solid per body and all dimensional and mechanical checks
   before and after reopening. Require five bodies and five placed STEP
   solids. Compare all five bed meshes to the native parts, including
   corners and locking features. Repeat the baseline independently.
   Run all applicable checks for guide45. Verify only the upper 5 of
   each guide is removed, with empty height 48, exposed height 35,
   unchanged stops, floor, drive poses, bridge geometry and loaded heights.
   Baseline empty height is 53, exposure 30 and loaded heights 83 and 248.
2. In both rack setups use actual faces, bounding sections and continuous
   swept envelopes. Check the full supported edge at center and play limits,
   contact at both longitudinal limits and blocked additional movement
   against each corner pair. Verify 16.5 clear between low stops and 22.5
   above. Check each disconnected drive's complete vertical withdrawal and
   reverse insertion through permitted play with neighbors seated. Check
   both USB directions independently for all four bays, including all-front,
   all-rear and mixed orientations. Use simultaneous 16 wide × 12 high
   illustrative plug prisms centered at the end faces, extending 30 outward
   along Y, through the full play range. Verify against the rack, bridge,
   neighboring devices and plugs. Distinguish intended contacts from
   penetration. Keep corner radii, real port offsets and cable bends pending.
3. Check all four keyed bar seats and both catches, bearing, positive
   obstruction, restrained root flexure envelopes and full released
   assembly and withdrawal paths. Verify locator positions and clearances,
   shelf contact, the 30 air space across both lower footprints, all air
   exits, independent forward removal and rear cable access. Keep the
   original lower-drive gaps and centered projections. Check the support
   polygons for the bare bridge and both rack setups empty, full and
   loaded in either outside bay alone. Use 1.25 g/cm³ plastic and 260 g
   per portable drive. Exclude lower drives and all hub mass.
4. Repeat the original manufacturing checks for each current body and
   variant. Keep the rack flat with a single 13,826.25 mm² contact,
   frames outer face down and bars bearing face down. Record all individual
   island outlines, narrow sections, local stability, growth and joins.
   Check actual bed bounds against 256 per axis with known additions and
   profile exclusions. Report unavailable slicer, GUI, Windows and physical
   evidence separately. Keep the original material guidance for bridge
   latches. No unit tests or conventional test-first phases.
5. From P, check both scripts separately with `bash -n`. Run the two
   supported commands serially and check that `./scripts/build.sh --alternate-clips`
   fails with unchanged published inventory and no new candidate. Verify
   the standalone build leaves the old set intact and the validated
   transition preserves all nine prior files and the old report in the
   backup. Inspect the active five-piece print list, staged repeat and
   guide45, hashes and logs. Verify a subsequent build on the new set
   leaves it unchanged. Keep all generated data out of Git.

#### U5–U6 — Assurance, documentation and delivery

Keep full assurance for coupled mechanical interfaces and the inventory
migration. One business domain covers storage and access for external
drives. No separate interacting domain requires architect review. The
removed local CLI switch is outside API/event review. No explicit
contract or security review was requested. Keep the original independent
code-reviewer wave, consolidated corrections and affected checks, final
qa-agent pass, qualifying repeat criteria and one final documentation-writer
pass. Review the full effective trace, both output inventories, prior backup,
CLI behavior, all motion and export evidence and all three working documents.
Parent prepares P's README and AGENTS and root README before review,
including removal of obsolete hub instructions, five-part print list,
no mixed bridge qualification, guide variation, loading, direct cabling,
support and evidence limits. Check editorial changes, commands and links.

Retain original U6 with these changes. Reconcile tracked edits and both
module deletions, preserve the approved invoking pair and all unrelated
work. Recheck the invoking model and installed inventory before transferring
accepted source changes. In invoking P repeat the U4 command and migration
checks on the actual prior set, retaining its backup and new validated
baseline. Replace every requirement to produce alternate clips with
guide45 validation and rejection of the obsolete option. Inspect new,
modified, deleted and ignored files, exact staged bytes and modes, and run
both Git whitespace checks. Commit the complete accepted change on local
`main` and non-force `git push origin main`. Verify fresh upstream, remote
commit, delivered tree, effective pair and local outputs. The previous
direct push reported a GitHub pull-request rule bypass. Report any such
server notice, use no protection override and stop on rejection. Retain
unique validation evidence in ignored project logs. Restore only verified
scratch changes to their detached baseline, including the two removed
modules, then remove the clean worktree without force after remote proof.
The original DRAFT, recovery and no-partial-push rules still apply. Done
requires every applicable original and A1 criterion, review disposition,
documentation, publication, backup, remote verification and cleanup.

#### Requirement-to-delivery trace

| Effective SPEC anchor | Units and ownership | Required evidence |
| --- | --- | --- |
| A1 purpose, hardware, hub retirement and impact 1 | U0–U4 parameters, rack, clip deletions, assembly, runner and publisher | Approved bytes, preservation, no active hub, five editable bodies, rejection of retired option, verified old and new inventories |
| Dimensions and use 1–3, impact 3 | U1, U3a, U4 geometry and rack checks | Supported long edges, centered and extreme play, guide and stop sections, both USB ends, mixed plugs, independent lift-out in both modes |
| Dimensions and use 4, original bridge steps 1–3, impact 4 | U1, U3c, U4 bridge and checks | Seating, reversible locks, raised envelope, independent lower access, ventilation and load margins |
| Original acceptance 1–2 and A1 impact 1–2 | U2, U4, U6 native validation, manufacturing, runner and publisher | Reopen, repeat, 45 variation, five STLs, STEP, report, backup and matched baseline |
| Original acceptance 5 and A1 impact 4 | U4–U5 print inspection and guides | Bed extents, contact islands, PETG, P2S and AMS 2 Pro limits, separate pending observations |
| Original acceptance 6 and A1 impact 5 | U4–U6 three documents and Git | Checked usage, measurements, commands, limitations, links, clean accepted scope, origin/main and worktree disposition |

#### A1 planning assurance

On 2026-12-30 the independent plan-readiness-reviewer verified the approved
effective SPEC digest above and reviewed the complete effective PLAN draft
(SHA-256 `5f61d0c3859e62f79012a412e034a67062575daf6078acbf9ca136eadae9733a`
before this record). The review covered repository and project rules,
FreeCAD procedure, current source interfaces, ownership, sequencing, geometry
and validation trace, prior-set migration, assurance, documentation and
delivery. It found no outstanding readiness gaps. Parent verified the prior
native and output hashes. Revised CAD and manufacturing evidence remain
for implementation.

### Approval record

On 2026-12-30 the owner replied “approve” to the explicit request for
approval of PLAN-four-drive-usb-rack-A1. This separately approves the
complete effective PLAN against approved SPEC-four-drive-usb-rack-A1,
including five-body migration, assurance, validation and delivery to main.
