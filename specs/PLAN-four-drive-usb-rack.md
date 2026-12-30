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
