# FreeCAD agent validation

## Authority and project contract

[Root AGENTS.md](../../AGENTS.md) governs approval, edited-document preservation,
modeling, manufacturing and artifact policy. Load applicable project `AGENTS.md`
and its README before work. This procedure defines future project requirements;
it supplies no runner, installation or verified runtime.

Each project README must define its working directory, exact build and validation
commands, arguments, runtime/version prerequisites, input/output paths, report
location, mutation behavior and failure exit behavior. State whether validation
builds a separate candidate or checks an existing staged document. Neither mode
may overwrite an edited or previously valid model before the preservation and
publication gates. Document a bounded execution budget and timeout/termination
behavior appropriate to the runtime and design; OpenSCAD's limit does not apply.
Installation or system-wide configuration requires user permission.

Before implementation, define project-specific acceptance criteria: expected
component/body names and counts, intended solids, permitted sketch degrees of
freedom, critical dimensions and numerical tolerances, supported parameter ranges,
repeat-build comparison criteria, and one representative parameter variation with
an expected geometric effect. Put these in the project README validation section,
consistent with approved design requirements. Resolve missing criteria before
claiming validation; do not invent tolerances or require byte-identical `.FCStd`
files as a generic reproducibility criterion.

## Ordered procedure

1. **Preservation preflight.** Apply the root edited-document gate before any
   build or amendment work. Compare the existing document hash to the last
   validated output record. Source changes alone do not mean the old document
   was independently edited. Missing/inconsistent provenance or a changed native
   document requires the user keep/discard decision. Preserve chosen edits and
   reconcile source using a separate candidate before replacing the document.
2. **Runtime discovery.** Record the Linux FreeCAD version and actual supported
   execution interface in WSL. Do not assume ordinary Python imports FreeCAD.
   Prefer supported non-interactive execution. Record unavailable runtime/GUI
   evidence; parsing Python is not a CAD build. Verify cross-version behavior
   before promising Windows interoperability.
3. **Staged build.** Build into a separate project-local staging directory using
   the documented command and budget. Capture command, logs, errors, exit status
   and timeout status. A nonzero exit, timeout or unhandled build error fails the
   candidate; exit zero alone does not establish success.
4. **Native checks.** Recompute and inspect failed features and sketch solver
   diagnostics. Require no failed required feature, no conflicting/redundant
   constraints, and only explicitly permitted sketch freedom. Check expected
   nonempty bodies, non-null valid shapes, intended solid counts and dimensions
   against project criteria. Inspect native feature history/editability; static
   solids or meshes cannot substitute for required native modeling.
5. **Persistence.** Save and reopen the staged `.FCStd` in FreeCAD, recompute,
   and repeat the required feature, sketch, body and dimension checks. Missing
   GUI inspection remains explicit; headless checks do not prove GUI usability.
6. **Exports.** Generate a native document and separate STL files for independently
   printable parts; support STEP export. Check requested exports exist, are
   nonempty and correspond to expected parts and dimensions. Document export
   coordinate systems and actual print orientations. File existence alone does
   not prove usable geometry; inspect exported geometry with available tools
   and report any unavailable checks.
7. **Repeatability and parameters.** Repeat the baseline build in separate staging
   and compare semantic geometry/structure against declared criteria. Build the
   representative parameter case separately, repeat applicable checks and confirm
   its expected effect. Retain the intended baseline as the publication candidate.
8. **Manufacturing.** Apply root P2S envelope, print orientation and first-layer
   island requirements in actual print poses. Record CAD bounds and manufacturing
   additions/profile exclusions when available. Report slicer and physical
   evidence separately; do not infer adhesion, fit or print success from CAD.
9. **Publication.** Publish only outputs that pass required checks together with
   matching provenance. Recheck that the previously published document has not
   changed since preflight. Preserve previous valid outputs and their record on
   failure; a partial output set must not be labeled validated. Missing required
   capability/evidence remains pending or blocked unless explicitly excluded by
   the user. Keep models, exports, staging and logs inside the project and outside
   source control unless an approved plan permits generated artifacts.

## Provenance and report

Publish a project-local record with each validated output set containing:

- Source identity: revision when available plus content hashes for all contributing
  source files, dependencies and effective parameter inputs, including dirty inputs.
- Runtime/version, complete invocation, working directory and relevant environment.
- Output paths and content hashes, including the generated native document hash.
- Validation criteria, results, log/report paths, repeat-build comparison and
  parameter-case identity/results. Record skipped or unavailable evidence explicitly.

The record binds exact generated files to their inputs and validation; timestamps
alone are insufficient. Preserve it with the previous valid output on failure.
Document its location in the project README. Finish with performed commands and
outcomes, failed/pending checks, output publication state and separate CAD, GUI,
slicer and physical evidence. Unit tests and conventional test-first work are
prohibited by root policy.
