# Implementation plan for the modular entryway shoe rack

Status: Approved

Approval: The user replied “approve” to the complete proposed implementation
plan on 2026-12-21.

Date: 2026-12-21

Authority is the [approved SPEC](SPEC-modular-shoe-rack.md), SHA-256
`de3eea72fe7526f61246746eebab0052f620aca45a334028fbd4de624a7cc8d5`.
Deliver one four-part FreeCAD level in PLA. Repeating the print list adds a
level. Five is the upper bound of a geometric check only. No predecessor
design changes. Limit investigation to this project, its Linux runtime,
manufacturing checks and the [shared procedure](../docs/agents/freecad-validation.md).
Preserve unrelated work including the observed `.codex/agents/developer.toml` edit.

## Location and prerequisites

The implementation parent owns Git and integration. Verify both effective
approvals and hashes at entry. The invoking checkout is
`/home/alexbanica/workspace/cad-designs` on existing `main`, tracking
`origin/main`. Both resolved locally to
`3a333a1dce8fbfeae463a11efb7bd70d202f91fa` at planning. This is observation,
not a pinned base. Fetch `git fetch origin +refs/heads/main:refs/remotes/origin/main`,
record the resolved SHA and require a compatible local main at that tip.
Stop on unavailable upstream, divergence, overlapping edits or unsafe index.

Use a clean detached worktree at the fetched SHA in
`/tmp/agent-worktrees/cad-designs/modular-shoe-rack`. Check registrations
and path first. If that exact registration is stale and its directory absent,
use only non-forced `git worktree remove` on that path and verify removal.
No other stale-path cleanup. Create with `git worktree add --detach` and
verify HEAD, common directory and cleanliness. Reuse only a proven same-run
recovery workspace after verifying its recorded state. Capture invoking
identity, HEAD, pair paths, bytes, SHA-256, index entries and HEAD presence.
Transfer both approved files byte-for-byte, verify and keep the originals.
This is same-main delivery with detached development, no new branch, PR
or distinct-branch origin cleanup. Leave invoking main unchanged until final
integration.

Planning found Ubuntu 24.04 x86_64 on WSL2 and no discoverable Linux
FreeCAD executable. After the preservation check, probe an available
Linux FreeCADCmd or FreeCAD [console interface](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Start_up_and_Configuration.md)
for version, noninteractive Python, Sketcher, PartDesign and export support.
Use a bounded 30-second probe and require positive completion evidence.
Document the actual verified interface. No Windows automation, ordinary
Python substitution or assumption of GUI compatibility.

Plan approval alone grants no installation permission. Only with separate
explicit user permission for a user-local install, if still missing, use
the [official FreeCAD release](https://github.com/FreeCAD/FreeCAD/releases/)
`FreeCAD_26.3-Linux-x86_64.AppImage` under `~/.local/opt/freecad/26.3/`.
Check the upstream SHA-256 against
`e2028091b1e4168ce75f62f49e9a6694932f7865911a712efed1368ee96c39b2`
and verify the download before execution. Preserve existing files, use
no system changes and verify console mode on the actual host. If unavailable
or unverified, finish safe independent work and report native validation
blocked, with no accepted delivery.

## Implementation units

Paths below use `P` for `designs/modular_shoe_rack/`. The parent fixes the
interfaces below, coordinates bounded developer assignments and serializes
integration, runtime use, shared checks and publication. Each child has a
five-minute maximum, a pinned input manifest and a single structured evidence
handoff. Split longer work into disjoint bounded steps. Children never
manage Git. Checkpoints report remaining work, next dependency, commit and
push state and have no approval effect.

### U1 — Fit and repeatable interfaces

Parent owns `P/src/parameters.py`, `P/.gitignore` and the acceptance section
of `P/README.md` before modeling. After preflight codify the SPEC table,
units, derived placements, tolerances, solver and export criteria below.
Ignore project-local `models/`, `exports/`, `staging/`, `logs/`, `reports/`,
Python caches and generated CAD backups. No tracked output placeholders.
Use one source of dimensions and named expressions in the native document.
Support shoe width 110–115 mm, inclusive, in the specified 300 × 135 length
and height envelope. Derive clear width as twice shoe width plus 20, and
overall width as clear width plus 28. Other fit dimensions use the SPEC
baseline. Reject invalid combinations. Record all component, joint and
spacing values and their design origin. Verify baseline arithmetic and the
110 mm case (240 clear, 268 overall) before handing off.

Use longitudinal side frames in YZ, mirrored across X, and full-width rails
at the specified Y centers. Each frame has a 170 mm shoulder height,
integral 6 mm upper keys and matching 6.5 mm underside pockets centered
near the two ends. Start with 8 × 12 mm rectangular keys in XY, 0.25 mm
clearance per lateral face and relieved entries. Keep broad bearing shoulders
and separate the keys from rail seats. Use flush recessed headed rail ends
that insert laterally at the enlarged entry and drop into narrower seats,
with load-bearing ledges and captive shoulders against lateral separation.
Allow 0.25 mm per sliding face, at least 2 mm positive shoulder overlap
and 5 mm drop. Preserve the 14 mm side allowance and rail envelope.
Use reversible section and joint detail defaults within those constraints.
Freeze and share the complete cross sections, seat coordinates and assembly
path before U2. Check residual walls, floor clearance and feasible insertion.

### U2 — One printable level

After U1, developers may work concurrently on **U2a** `P/src/components/frame.py`
and **U2b** `P/src/components/rail.py` against the frozen interface. U2a
builds the open perimeter, bracing, seats, floor and stack registration.
U2b builds the flat bearing strip, stiffening ribs and headed ends. Preserve
continuous load paths and avoid unsupported closed roofs. Both use fully
constrained Sketcher profiles, named PartDesign pads, pockets and suitable
edge treatments. Require one contiguous valid solid per instance, no
static replacement geometry. Review both against the interface before
integration. Parent owns **U2c** `P/src/main.py` after both, assembling
`FrameLeft`, `FrameRight`, `RailFront`, `RailRear` in named frame and rail
groups in one document. Reuse geometry functions for identical parts.
Include no shoe bodies or extra levels in the delivered assembly.

Compare two whole-level candidates with unchanged interfaces and footprints.
Start with open braced frames and inverted U rails, varying web/rib thickness
between 1.6 and 2.0 mm while preserving joint stock, bearing strips and
external depth. Use the same PLA and 0.4 mm nozzle assumption for comparison.
Screen both for fit, print pose, continuous sections, bracing, seat margins
and relative rail bending stiffness using midspan section second moments.
Explain differences without inferring load capacity. Replace infeasible
sections within scope until two feasible alternatives have been compared.
Apply the SPEC material rule to the entire level, including supports when
sliced, breaking ties by higher bending stiffness. Keep the chosen geometry
alone in the final build and retain comparison evidence.

### U3 — Build, validate and publish

After U1, a developer owns **U3a** `P/scripts/build.sh`, `P/scripts/validate.sh`
and `P/src/runner.py` for preflight, execution, staging and provenance.
This can overlap U2 source work. After U2c, **U3b** owns `P/src/validate.py`
for ordered native and manufacturing inspection. Parent runs integrated
checks after both, first for comparison and then for the selected baseline.
Use the [repository rules](../AGENTS.md). Unit tests and conventional
test-first work are prohibited and inapplicable.

From P run `bash -n scripts/build.sh`, `bash -n scripts/validate.sh`,
`./scripts/build.sh` (new staging candidate only), then
`./scripts/validate.sh` (fresh separate candidates, validate and publish).
No required arguments. Record the verified runtime path and invocation.
Limit build to 180 seconds and validation to 600 seconds total, terminating
the process group with TERM then KILL after 10 seconds. Report timeout,
stderr, status and explicit completion markers. Return nonzero for missing
results, errors, failed checks or incomplete publication. Use unique local
staging per run and keep failure logs. No source mutation by those commands.

1. Before building, check for existing native documents in both checkouts,
   including ignored paths, against their most recent verified output hashes.
   Missing or uncertain provenance or changed documents require the user's
   keep/discard decision before affected work. Preserve kept edits, reconcile
   them to Python and validate a separate candidate before replacement.
   Never assume timestamps establish equivalence. Probe the runtime next.
2. Build the staged baseline. Check recompute, named feature history, editable
   dimensions, four named bodies with one valid nonempty solid each, zero
   sketch degrees of freedom and no redundant, conflicting or failed features.
   Save `modular_shoe_rack.FCStd`, close, reopen and repeat. Compare named
   dimensions and placements within 0.01 mm, volumes within 0.01% relative
   across builds and no unintended solid intersection over 0.001 mm³.
   Numerical thresholds are for CAD checks only. Ensure actual positive
   clearances and engagement satisfy the minimums independently.
3. Export one STL per body in its print pose and an assembly STEP. Reopen
   STEP and inspect solids and bounds. Check STL identity, closed manifold
   geometry, positive volume and bounds within 0.1 mm of the oriented part.
   Document assembly-to-print transforms. Repeat baseline in separate staging
   and compare names, feature types, constraints, solid counts, dimensions,
   placements and volumes. Repeat applicable checks at shoe width 110,
   confirming 10 mm less rail span and overall width with unchanged seats,
   depth, vertical pitch and overlap. Publish only the selected baseline.
4. Check seated contact areas, joint clearances, tip gaps and interference
   throughout insertion and reverse removal with swept volumes per straight
   segment, including both rails together. Verify two centered shoe envelopes,
   support overlap on both rails, front access and overhead clearance.
   Sweep each shoe horizontally along Y at the sole plane from fully clear
   of the front to its centered position and back, with its neighbor in
   place. Repeat for the pair together, on the standalone level and under
   the next level. Require no obstruction by either frame, rail ends,
   adjacent shoe or upper level. Allow only intended sole contact.
   Check temporary vertical transforms for counts 1–5, including vertical
   approach/removal and coplanar shoulders. Inspect each supporting interface
   and floor polygon. Report signed horizontal distance from the projected
   combined center of mass to the nearest support edge for empty, fully
   paired, and left/right single-shoe loads including top-only. Use uniform
   CAD solids at an assumed 1.24 g/cm³ and centered 0.5 kg per reference
   shoe for illustration, document limitations and reject nonpositive margins.
   This evaluates static geometry only.
5. For each candidate record cm³ and quantities by body, the total, rail
   sum below 172.5 cm³ and percentage saving versus the SPEC deck. Prefer
   comparable complete PLA slices if available. Report settings, additions,
   exclusions and total grams or label CAD proxy and missing evidence.
   Inspect one part per plate, frames broad face down, rails bearing face
   down at 45 degrees in XY. Require stable Z0 contact, no floating starts,
   P2S bounds on all axes including available manufacturing additions and
   AMS 2 Pro compatibility. Map each separate contact island's footprint,
   area, narrow dimensions, necks, growth, individual support polygon and
   projected mass until substantial joining. Inspect at first layer (assume
   0.2 mm absent a profile), subsequent layers through joins and critical
   section changes. Resolve fragile starts accessibly without fusing gaps.
   Distinguish nominal fit from usable slicer fit. No scaling or splitting.
6. Recheck preflight identities immediately before publication. Publish
   `models/`, `exports/` and `reports/validation.json` as a matched set using
   staged replacements with rollback and preserved prior files. Record
   source hashes, revision and dirty state, dependencies, effective parameters,
   environment, runtime, commands, criteria, results, log paths, skipped
   evidence and output hashes. Preserve logs under `logs/`. Keep previous
   valid outputs on failure. Report GUI, slicer and physical evidence
   separately. Missing optional observations remain pending. No printer
   operation or claim of physical safety, adhesion or successful fit.

### U4 — Assurance, documentation and acceptance

Single domain of modular shoe storage. Modeling, validation and production
guidance serve the same physical design. No interacting business domains
or additional architect review. Full assurance covers executable build
scripts, data preservation, provenance and integrated geometry. No API or
event contract change or explicit contract/security review request, so no
contract or security specialist. Reassess upon scope changes.

Parent freezes the complete integrated diff including new files, baseline,
pair hashes, trace, commands, results and gaps. One independent code-reviewer
covers U1–U3 and the integrated boundary. Parent assesses all findings,
coordinates a consolidated correction batch and reruns affected checks.
Then a distinct qa-agent checks the final candidate against the entire
trace, including reopened geometry, exports, quantity/material arithmetic,
joint paths, horizontal shoe insertion and withdrawal sweeps, stacking,
first-layer evidence and preservation records.
QA uses read-only evidence or separately staged inspection, never publication.
Record evidence, severity, impact, benefit, remedy and amendment class.
Repeat the full cycle only for confirmed required-check or acceptance failure,
regression, contract incompatibility, high/critical security defect or blocked
requested behavior with benefit exceeding impact. Apply the implementation
amendment procedure for new required decisions. No skipped required evidence.

After final QA one documentation-writer owns root `README.md`, `P/AGENTS.md`
and final `P/README.md` including the serialized U1 handoff. Cover actual
prerequisites, exact commands, paths, budgets, failure and preservation
behavior, validation criteria, parameters, supplied versus chosen dimensions,
assembly and release, shoe measurement, one-level parts and print poses,
material results, repeat-print guidance and evidence limits. Keep local agent
instructions minimal with links to root, procedure and validation section.
Parent checks links and consistency, inspects new files, runs `git diff --check`
and verifies documentation matches the validated source.

## Requirement-to-delivery trace

Paths are those owned by the named units above. Anchors use SPEC headings
and paragraph or bullet order.

| SPEC anchor | Unit and output | Acceptance evidence |
| --- | --- | --- |
| Purpose and scope, both paragraphs | U1, U2c, U4, no other designs | Single four-body PLA level, exclusions and scoped diff |
| User requirements and dimensional basis, all rows and fit limits | U1, U2, U3b, U4 | Table dimensions, width variation, shoe envelope, overhang, documentation |
| One repeatable level 1–2 | U2a–c, U3b | Open parts, keyed seats, bearing, swept assembly and release |
| One repeatable level 3–4 | U2a, U2c, U3b | Floor, shoulders, vertical access and transforms through five only |
| Filament objective, introduction and bullets 1–3 | U2, U3b, U4 | Two candidates, stiffness rationale, part totals, deck comparison, slice evidence or proxy |
| Acceptance and validation 1 | U1, U2, U3a–b | Native features, persistence, variation, valid exports, provenance |
| Acceptance and validation 2–3 | U3b, U4 | Individual and paired shoe sweeps in and out, interference checks, signed stability margins and limitations |
| Acceptance and validation 4–5 | U3b, U4 | P2S poses, islands, separate evidence tiers, no unit tests |
| Documentation and preservation | U1, U3a, U4, parent delivery | Instructions, links, matched local output, unchanged prior designs |

## Reconciliation and Definition of Done

Parent reconciles all tracked, untracked, ignored output and staged paths
against the approved pair, accepted diff and provenance. After U4 require
the same detached base, unchanged origin pair and no concurrent overlap.
Refresh and verify local and remote main still match the base. Integrate
only accepted source and documentation into the invoking main by verified
path transfer, preserving unrelated changes and the approved pair already
there. Verify file hashes, modes and diff. Recheck native preservation and
rerun the documented build and validation from the integrated project for
durable local outputs. Compare semantic results before staging. Stop on
mismatch or failed checks. Keep all generated data outside Git.

Stage only the approved pair and accepted U1–U4 paths. Inspect the complete
staged diff, run `git diff --check` and `git diff --cached --check` and
verify no unrelated staged changes. Commit on local `main` and non-force
`git push origin main`. Verify tracking, fetched remote SHA, commit paths
and exact approved artifacts on `origin/main`. Confirm no accepted source
left uncommitted. Only after verified delivery and durable output transfer,
reconcile the temporary workspace against the delivered commit. Stage only
the identical accepted paths in the detached worktree, require its index
tree to match the verified commit tree and no unstaged changes, then use
non-forced `git switch --detach` to that commit. Preserve unique evidence
in the main project's ignored logs and verify the inventory before removing
only the clean worktree without force. Do not
discard edits or unique generated work to achieve cleanup.

Repository main-only delivery excludes publishing incomplete checkpoints.
For a blocker exhaust safe independent work, preserve the workspace and
report DRAFT with exact evidence, branch, SHA, outstanding criteria and next
step. On failed push retain the local commit, verify ancestry, pair, state
and remote before any safe retry. Never force, divert to another branch or
overwrite conflicting work. Resume from verified retained state only.
Completion requires all trace criteria, assurance, documentation, validated
local outputs, verified main delivery and safe disposition. Report residual
GUI, slicer, material, load, joint wear and physical limits separately.

## Planning assurance

On 2026-12-21 the independent plan-readiness-reviewer checked the approved
SPEC above and the full draft with SHA-256
`7fa2e67e19f898c3a273870141cd1c2f9f63efd518e6b4618aab150f3a0c04ac`
against the shared validation and planning rules. Coverage included scope,
trace, sequencing, ownership, validation, assurance and delivery. The
reviewer identified one medium gap in shoe movement evidence. Accepted
and corrected in U3 step 4, U4 QA and the acceptance trace. The parent
also made clean worktree reconciliation explicit. No SPEC behavior changed.
The same reviewer independently rechecked the corrected full draft
(`f664ef383c8880edcee90310ac37541ac776df18e2500f743e23bc80f370d728`),
confirmed the gap resolved and returned no remaining findings. This entry
records that result only. Runtime and physical evidence remain unverified.
