# Repository Instructions

## Scope

These instructions apply to this repository of OpenSCAD and FreeCAD designs.

## Development Approach

- Behavior-changing work must start from an approved spec under `specs/`.
- Keep generated models and exports, including `.FCStd`, STL, STEP and 3MF files, out of source control unless the project's approved plan explicitly adds them.
- For OpenSCAD designs, prefer one editable `.scad` source file per coherent design unless a spec approves a multi-file split.
- Design and printing guidance should maintain compatibility with the Bambu Lab P2S printer and AMS 2 Pro unless an approved spec explicitly narrows or changes printer support.
- Printable versions must be Bambu Lab-friendly. Unless an approved spec explicitly allows a different layout, printable versions must not contain floating objects, every printable object should be separable and printable independently, and every printable object should be oriented with its broadest, most material-heavy, or most stable face downward on the printer plate.
- For either CAD system, every new spec must distinguish supplied measurements from chosen CAD dimensions and document manually entered dimensions, including PCB dimensions, dimensions between components and component sizes.
- Every implementation performed in a linked Git worktree must use `main` as
  its delivery branch. After validation and final worktree reconciliation, the
  main agent must automatically integrate the complete accepted change set into
  local `main`, commit it there, and push it to `origin/main`. Detached HEADs and
  task branches may be used only as temporary implementation mechanics; delivery
  is not complete until `origin/main` contains the accepted commit. If `main`
  cannot be updated or pushed safely, stop and report the blocker instead of
  delivering the implementation on another branch.
- For implementation performed without a linked worktree, committing and
  pushing directly to the `main` branch remains acceptable when otherwise
  unspecified.

## CAD Selection

At the start of each future spec-plan for a new design, ask whether the user
wants OpenSCAD or FreeCAD before authoring its SPEC. Honor an explicit selection
already supplied for that design without asking again, and record the selection
in its SPEC and PLAN. Existing-design modifications retain their CAD system
unless the user explicitly requests migration. Repository workflow documentation
work does not require a CAD selection. OpenSCAD-specific source, render,
reference-model and validation rules below apply to OpenSCAD designs.

## FreeCAD Project Rules

Each future FreeCAD design uses an independent `designs/<project_name>/`
directory with this default layout:

```text
AGENTS.md
README.md
src/main.py
src/parameters.py
src/components/
scripts/build.sh
scripts/validate.sh
models/
exports/
```

This is a repository convention, not a mandatory FreeCAD filesystem standard.
Future projects create these files as appropriate; this workflow change creates
none. Keep source modules, build scripts, generated models, exports, staging and
execution logs inside the project. Centralize parameters, reuse component modules
without duplicating geometry logic, and modify only relevant modules during
maintenance.

Use one native `.FCStd` assembly document by default, with meaningful groups and
separate PartDesign bodies for physical components. Containing an assembly does
not itself require an assembly solver or joints. Document a design-specific
reason before using multiple documents. Python is the authoritative design
definition; native GUI editability is required, and manual GUI edits must be
reflected in source to survive regeneration.

Before implementation or amendment work continues against an existing FreeCAD
project, check whether its `.FCStd` document changed since the last verified
source-generated build. Each project must maintain sufficient build provenance;
timestamps alone do not establish source equivalence. Independent document edits
or uncertain equivalence, including missing provenance, require pausing affected
work and asking the user whether to keep the edited document's changes before
continuing. Amendment authorization does not waive this question. Do not overwrite
the document, regenerate over it or assume permission to discard edits.

If the user keeps edits, preserve the edited document and reconcile them into
authoritative Python/parameter source before regeneration. Do not promise automatic
conversion of arbitrary GUI feature-tree edits into maintainable Python. Build a
reconciliation candidate separately and validate it before replacing the preserved
model. If the user explicitly discards edits, proceed from source under that
instruction. Missing ability to inspect or reconcile chosen edits blocks affected
work and never permits silent loss.

Use the native FreeCAD Python API, constrained Sketcher sketches and native
PartDesign features such as Pad, Pocket, Hole and Fillet where appropriate.
Preserve meaningful feature names/history, named dimensions and centralized
parameters, using expressions or spreadsheet aliases where appropriate. Static
`Part::Feature` solids or mesh objects must not substitute for editable native
features. STL and STEP are supplementary outputs, never the editable master.

Build, validate and export in Linux inside WSL with a Linux FreeCAD runtime.
Windows FreeCAD is optional for opening/editing `.FCStd`, not an automated
execution dependency. Do not assume ordinary WSL Python can import FreeCAD.
Inspect available runtime, version and interfaces before selecting the project's
documented command; prefer supported non-interactive execution. Future installation
or system-wide configuration requires user permission. Check cross-version
compatibility before promising Windows interoperability.

Each project documents one complete build command and a validation command.
Require actual FreeCAD execution with captured logs, errors and exit status,
recompute and failed-feature diagnostics, sketch constraint health, non-null valid
shapes and expected nonempty component bodies. Save and reopen the native document
to validate persistence. Report missing runtime or GUI evidence truthfully;
Python parsing alone cannot establish a successful CAD build.

Build into staging and publish only validated outputs, preserving a previously
valid model on failure and honoring the edited-document gate above. Generate a
native `.FCStd`, separate STL exports for independently printable parts and support
STEP export. Validate repeat builds and a representative parameter change when
implementing a future project. Generated artifacts remain outside source control
unless the project's approved PLAN explicitly permits them. This documentation
change installs nothing, creates no runner, template, example or models, changes
no existing designs and claims no runtime verification.

## Hard P2S Manufacturing Boundary

For both CAD systems, do not accept a printable part or plate layout exceeding
the Bambu Lab P2S nominal **256 × 256 × 256 mm (X/Y/Z)** build volume. Check
bounding extents in the actual intended print orientation, including supports,
brim and other manufacturing additions when specified or available. Account for
active slicer/profile exclusions and required clearances; nominal envelope fit
alone does not prove usable slicer fit. If fit cannot be established, do not label
it confirmed printable.

Flag an oversized requested part before design approval and obtain a user-selected
reduction, orientation change or split into independently printable parts. Never
silently scale or split. Larger assemblies are allowed only when each manufacturing
unit fits individually. Multiple plates are allowed, but every individual plate
must fit. Ordinary design approval must not introduce a blanket exception. Preserve
stable print orientations, first-layer assessment, AMS 2 Pro compatibility and the
distinction between CAD, slicer and physical evidence. This prospective policy does
not revise existing geometry.

## OpenSCAD Rules

- Target OpenSCAD 2021.01-compatible syntax for current and future `.scad` files.
- Avoid external library dependencies unless the approved spec and README document them.
- Keep user-adjustable variables near the top of each `.scad` file in a clearly labeled `Adjustable Parameters` section.
- Group adjustable variables by purpose and keep derived values in a separate `Derived Values` section.
- Use descriptive `snake_case` names.
- Use `_mm` for linear dimensions and `_deg` for angles.
- Do not redefine user-adjustable values inside modules.
- Use named modules for major printable parts, previews, and repeated helper geometry.
- In every new or modified `.scad` file that exposes `render_mode`, set its
  source default to `"printable_layout"`. Keep assembly, individual-part,
  electronics, and other supported modes available only as explicit overrides.
- Future `.scad` files that require Raspberry Pi Zero board geometry should use `designs/pi_zero.scad` as the fit and clearance reference instead of duplicating board models.
- Future `.scad` files that require Raspberry Pi 5 board geometry should use `designs/rpi5.scad` as the fit and clearance reference instead of duplicating board models.
- Dependent cases, supports, enclosures, and accessories should keep these Raspberry Pi reference models toggleable from child designs.

## First-Layer Robustness

When creating or changing printable geometry, assess each independently printed
first-layer island, even when those islands belong to one connected completed
part. Connected final geometry and overall stability do not establish
first-layer adhesion robustness.

- Identify every separate bed-contact island in the printable pose. Report its
  modeled footprint shape, contact area, characteristic/narrow dimensions and
  thin necks; identify the height where it joins substantial geometry.
- Inspect initial growth and assess each small island's modeled stability
  against its own contact/support polygon until those connections form. Do not
  substitute the completed body's total bed area or global centre of mass for
  independently printed islands. Document the analyzed heights and limitations.
- Prefer broader, stable starting footprints. Resolve fragile small/narrow
  contacts through scoped geometry changes or a documented, accessible printing
  strategy while preserving fit, motion and captive clearances. Do not add
  indiscriminate brim, support or connections that fuse moving bodies or gaps.
- Report CAD geometry/initial-island checks, slicer first-layer/toolpath review
  and physical adhesion/print results separately. Inspect slicer evidence when
  available; if unavailable, state that it is pending. CAD connectivity, Z0
  contact, renders and COM checks do not prove adhesion or a successful print.
- Do not claim an actual first-layer failure is fixed without a successful
  physical first-layer result. Record any remaining printer, plate, filament,
  profile or later-layer risks without inventing a cause or evidence.

Use the repository's permitted bounded geometry/render validation. Unit tests
and conventional test-first phases remain prohibited. This rule adds no
unrelated audit, printer operation or requirement to fabricate unavailable
slicer/physical evidence as a condition of modeled delivery.

## Validation

Unit tests are not allowed in this repository. Do not create or run unit tests,
even when a generic workflow would normally require them. Automatically mark
the unit-test and conventional test-first phases as not applicable and skip
them for all work in this repository.

This does not waive repository validation requirements. Apply the FreeCAD checks
above to FreeCAD projects. For OpenSCAD designs, OpenSCAD assertions,
bounded renders, geometry inspection, and `git diff --check` remain applicable
when required by the changed scope, an approved spec or plan, or a user request.

OpenSCAD is installed in the local environment and may be used for implementation support, fit inspection, and QA.

Allowed OpenSCAD usage:

- Render `.scad` files locally to inspect whether geometry is connected, aligned, and plausibly printable.
- Only render printable_layout and assembly without including electronic components.
- Any background terminal that takes more than 15 seconds to render should be stopped.
- Export temporary preview artifacts to `/tmp` for review when helpful.
- Use OpenSCAD-generated previews to evaluate clip engagement, pod attachment, hole placement, cutout alignment, wall continuity, and other visible printability risks.
- Use OpenSCAD as a supplement to code review when a user asks for stronger confidence in fit or printability.

Constraints:

- Do not add generated mesh exports such as STL, STEP, 3MF, OFF, or similar artifacts to source control unless an approved spec explicitly requires them.
- Prefer temporary outputs under `/tmp` when generating local inspection artifacts.
- Treat OpenSCAD render review as visual validation, not as a substitute for physical measurement, slicer inspection, or test prints.

Minimum validation for repository changes remains `git diff --check`. When working in git, run:

```sh
git diff --check
```

When a change affects printable geometry and OpenSCAD-based inspection is useful, additionally run local OpenSCAD renders or exports as needed and report what was visually validated.

## Documentation

Update `README.md` when design behavior, render modes, parameters, printing guidance, or validation workflow changes, including CAD-assisted validation guidance. FreeCAD project README files must document their commands, prerequisites and the rules above.

After delivered SPEC/PLAN artifacts are reconciled and removed, current `.scad`
source for OpenSCAD and Python/parameter source for FreeCAD are the geometry authority and `README.md` is the durable usage,
dimension, printing, and validation guide. Historical specifications remain in
Git history. Never restore an older calibration merely because it appears in a
historical artifact; verify current source values and the latest README fit
notes first.

Treat boundaries such as an unchanged printed base or a cover-only calibration
as hard scope constraints. A replacement-cover adjustment must not alter base
receiver, catch, opening, or wall geometry unless a separately approved change
explicitly authorizes a base revision. OpenSCAD parsing, assertions, CSG/STL
generation, and visual inspection validate only the modeled geometry; they do
not prove slicer output, printer tolerances, material behavior, hardware fit,
retention cycles, cable safety, airflow, or thermal safety.
