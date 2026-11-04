# Repository CAD workflow support implementation

Status: Approved

Approval: User explicitly approved the complete proposed PLAN in this conversation
on 2026-11-04 after the required explorer and architect assurance.

Date: 2026-11-04

## Authority and final state

Implement `specs/SPEC-freecad-workflow-support.md`, approved by the user on
2026-11-04. Change only `AGENTS.md` and `README.md` as implementation files;
retain the new SPEC/PLAN as delivery evidence. Do not edit any earlier approved
artifacts listed in the SPEC. Existing designs, host configuration and installed
skills remain unchanged. No model, runner, template, installation or example.

Use current root instructions and relevant README introductory/validation guidance
as the named source patterns. No renewed environment, CAD or dependency research
is needed. External references already recorded in the SPEC suffice.

## Checkout and delivery

Planning stays in `/home/alexbanica/workspace/openscad-designs`, currently on
`main` at `8b70f251642ecf8f1011a6ea33cbaaa54d7d392d`, with only the new planning
artifacts untracked. Implementation uses the isolated linked worktree
`/tmp/agent-worktrees/openscad-designs/freecad-workflow-support`, initially
detached from freshly fetched, verified `origin/main`. Record that resolved SHA
before edits. If upstream has changed, inspect only conflicts with this bounded
documentation scope; stop if approved behavior or ownership cannot be preserved.

Byte-verify artifact transfer while retaining invoking content/index/HEAD state.
Reject dirty, conflicting or unexpected worktree/path states; only an exact
registered-but-absent temporary path may be removed non-forcibly and recreated.
Preserve unrelated edits throughout. Children never manage Git or worktrees.

The delivery branch is **main**, destination **origin/main**, as required by
repository policy. After acceptance, reconcile the complete change set into the
invoking local main, verify safe ancestry against refreshed origin/main, inspect
the exact staged diff and commit there. Push non-forcibly to origin/main and
verify the remote contains the accepted commit and the upstream is origin/main.
Do not deliver a task branch. Do not reset, overwrite, stash or rewrite concurrent
work. If main reconciliation or push is unsafe/unavailable, retain recoverable
work and report blocked DRAFT with exact unmet delivery evidence. Remove only
the clean temporary worktree after verified reconciliation and delivery.

PLAN approval plus subsequent valid implement entry authorizes this bounded
commit/push lifecycle; planning itself performs no Git mutations beyond artifacts.

## Units and ownership

| Unit | Ownership | Prerequisite | Completion and checks |
| --- | --- | --- | --- |
| U1 | `AGENTS.md` | Approved pair; verified worktree/base | Add CAD selection, FreeCAD architecture/native modeling, WSL execution, preservation gate, validation/export rules and hard P2S gate; preserve applicable OpenSCAD rules. Inspect against SPEC trace. |
| U2 | `README.md` | Verified U1 handoff | Add concise usage guidance, default project tree, future commands/prerequisites expectations and matching limits/preservation rules; do not claim scripts or runtime exist. Inspect against U1 and SPEC. |
| U3 | Integrated diff; parent-owned SPEC/PLAN and Git | U1/U2 and assurance | Resolve supported findings, validate, document actual evidence, reconcile, commit and push to main; verify remote and clean up safely. |

One bounded developer owns U1 and U2 sequentially, with disjoint file ownership
and no concurrent writer. Parent owns requirements, acceptance, artifacts and Git.
Use fresh specialist context with exact artifact hashes and read-only/owned-path
boundaries. Every launched assignment has a five-minute limit, a three-minute aim,
stable unit ID and the required JSON handoff. Parent interrupts overdue work,
retains verified partial evidence and resplits remaining work; no silent fallback.
Only one mutator at a time; independent read-only review may run concurrently.

## Assurance and correction

Select **full** assurance conservatively: instructions prescribe future agent
approval and overwrite boundaries, which are authority-sensitive. After U1/U2,
freeze the complete integrated diff and artifact hashes. Run one independent
code-reviewer and one security-reviewer wave over both documentation files,
especially the mandatory user preservation decision and installation boundaries.
Contract review is not applicable: this delivery defines no executable public or
shared producer/consumer interface, schema or wire format. Documentation of future
project commands is not an implemented executable interface.

Parent disposes every supported finding, then one developer applies a consolidated
in-scope correction batch and affected checks. Run one final read-only qa-agent
pass for SPEC coverage and documentation consistency. Repeat the full cycle only
for qualifying acceptance failures/regressions or high/critical security defects.
Finally invoke documentation-writer once to synchronize both documents within
the approved semantics; it must stop on semantic mismatch. Parent checks its diff
and reruns affected checks before Git reconciliation.

Unit tests and conventional test-first work are prohibited/not applicable.
No FreeCAD/OpenSCAD execution, installation, slicer or physical checks apply.
Validate with full diff inspection, the requirement trace, explicit review of
existing OpenSCAD rules, `git diff --check`, and staged-path inventory. New-file
planning artifacts also receive whitespace inspection because ordinary unstaged
diff checks omit untracked files. No executable success claims.

## Requirement-to-delivery trace

| SPEC anchor | Unit / paths | Evidence |
| --- | --- | --- |
| Purpose and scope; Preservation and regression boundaries | U1/U2/U3; both docs and retained pair | Exact changed-path inventory; no historical-artifact, design or environment mutations |
| Workflow selection | U1/U2; both docs | New-design question, explicit-choice reuse, existing-design continuity, documentation exemption |
| FreeCAD project convention, paragraphs 1–3 | U1/U2; both docs | Exact default tree, project-contained files, modular sources, single native assembly, justified multiple documents |
| FreeCAD project convention, Python/GUI authority and preservation paragraphs | U1/U2; both docs | Python authority; pre-work provenance check; uncertainty triggers ask; keep/discard paths; no overwrite or assumed discard; amendment gate retained |
| Native editable modeling | U1/U2; both docs | Sketcher/PartDesign, named parameters/history; no static-solid or mesh substitute |
| Future execution and validation, paragraphs 1–2 | U1/U2; both docs | WSL-native runtime discovery, installation permission, optional Windows GUI, real execution/recompute/sketch/shape/body/reopen diagnostics |
| Future execution and validation, paragraph 3 | U1/U2; both docs | Staging/preservation, native model, separate STL, STEP support, repeat/parameter checks, generated-artifact policy |
| Hard P2S manufacturing boundary | U1/U2; both docs | 256 mm XYZ in print pose, manufacturing additions/profile restrictions, user decision for oversize, per-unit/plate checks and evidence limits |
| Preservation and regression boundaries, dimensions | U1/U2; both docs | No example measurements; future manually entered dimensions identified |
| Acceptance and documentation, all criteria | U3; integrated diff | Independent reviews, final QA, writer, diff/whitespace/path checks; no runtime verification claims |

## Stop conditions, checkpoints and Definition of Done

Stop affected work for missing authority/input, unsupported behavior, unsafe Git
state, unavailable required capability or irreconcilable edited-document handling.
Use required automatic implementation amendments for newly necessary in-scope
changes after valid implement entry; do not invent approval or weaken boundaries.
Temporary agent-capacity saturation queues work rather than ending execution.

Report sequential `Checkpoint XX` updates with completed/upcoming work and truthful
commit/push state. Unit handoffs and checkpoints do not pause execution: after
development comes the review wave, correction, QA, final documentation and delivery.

Done means all SPEC criteria traced and satisfied, supported findings resolved,
required assurance and whitespace checks complete, only accepted paths delivered,
origin/main verified to contain the accepted commit, and safe worktree reconciliation
complete. Otherwise report blocked DRAFT with recoverable work and exact remaining
criteria, never completed delivery. No deployment or installation follows.

## Plan assurance

On 2026-11-04, independent read-only explorer (`plan-explorer`) and architect
(`plan-architect`) assignments reviewed the complete approved SPEC and initial
PLAN draft, verifying SPEC SHA-256
`d4d97858b46ac13f73cda87142a507e95d55651b059250ad278d372ea5a117e1`
and reviewed PLAN SHA-256
`d6c46e22021f47ec3a5311233ba1d4bbd25f581fe69290b5e2fe28339c975204`.
Both returned complete, valid JSON handoffs with no findings. Explorer traced
file inventory, checkout assumptions, requirements and validation against current
AGENTS/README. Architect assessed scope, ownership, sequencing, CAD-specific rule
qualification, edited-document protection, hard printer limits and main delivery.
The parent verified those handoffs and accepted their bounded assurance evidence;
there were no corrections to reconcile. This assurance record is the only change
after the reviewed draft. Neither review claimed runtime or remote verification.
