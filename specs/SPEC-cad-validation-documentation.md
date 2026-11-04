# CAD validation documentation ownership

Status: Approved

Date: 2026-11-04

Authority: User explicitly invoked `$super-agent implement the suggestions` after
the DOC-ARCH-01 architect review. Recorded under the direct lower-assurance
workflow; this is not approval or completion of the default implement lifecycle.

## Purpose, inputs and scope

Implement the reviewed documentation split and resolve validation ambiguities.
Inputs are current AGENTS.md/README.md and the prior architect findings F1–F5.
No hardware measurements or CAD dimensions are introduced. No CAD selection is
needed for documentation work.

## Delivered behavior

Root AGENTS.md owns agent policy and requires linked FreeCAD/OpenSCAD validation
procedures. README owns user guidance and commands; future project README files
own executable usage and design-specific validation criteria. Future local
AGENTS files add only project-specific agent instructions and links.

FreeCAD procedure orders preservation preflight, runtime discovery, staged build,
native diagnostics, save/reopen, exports, repeatability, parameter variation,
manufacturing assessment and validated publication. It defines project criteria,
command mutation/failure/budget contracts and minimum provenance linking exact
inputs, runtime, outputs and validation. Semantic comparison is project-defined;
byte-identical native files are not a universal requirement. Missing evidence is
reported explicitly, with CAD, GUI, slicer and physical results distinguished.

OpenSCAD procedure centralizes allowed modes, electronics exclusions, bounded
execution, temporary artifacts and scope-based geometry/evidence checks. README
retains user inspection examples with explicit agent-policy links and removes
stale local-execution prohibitions.

## Prior artifacts and preserved behavior

References: [earlier SPEC](SPEC-freecad-workflow-support.md) and
[earlier PLAN](PLAN-freecad-workflow-support.md). Preserve their content/status.
This change supersedes their documentation-placement requirement to explain the
full workflow in both root documents: detailed procedures now live in linked
files. CAD selection, native editable modeling, source authority, edited-document
keep/discard gate, Linux WSL execution, installation permission, generated-artifact
policy, OpenSCAD execution limits, P2S boundary and first-layer obligations remain.
The provenance and acceptance contracts clarify future implementation duties.

## Constraints, assumptions and impact

No runner, template, installation, model, source geometry, export or printer
operation. Future FreeCAD projects must provide actual commands, tolerances and
execution budgets rather than treating this guide as a runnable implementation.
Documentation-only work remains subject to unit-test prohibition. No external
research or runtime capability claims. Existing design commands and dimensions
are retained; this is not a general audit of the design catalogue.

## Validation and documentation

Changed-path/diff inspection, relative-link and heading-target inspection, new-file
whitespace inspection and git diff checks are performed. CAD execution, slicer,
physical checks and longer validation are skipped as outside this documentation
scope. Unit tests/test-first phases are prohibited/not applicable. Independent
QA and code review are skipped under explicit super-agent execution.

Affected documentation: AGENTS.md, README.md, docs/agents/freecad-validation.md,
docs/agents/openscad-validation.md and this new SPEC/PLAN pair.
