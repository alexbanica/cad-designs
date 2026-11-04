# Repository CAD workflow support

Status: Approved

Approval: User explicitly approved the complete proposed SPEC in this conversation
on 2026-11-04, after addition of the edited-document preservation gate.

Date: 2026-11-04

## Purpose and scope

Teach future agents how to plan and deliver editable FreeCAD designs alongside
existing OpenSCAD designs. The delivered implementation changes only root
`AGENTS.md` and `README.md`. This SPEC and its subsequent PLAN are planning
artifacts, not additional runtime components.

The user's clarified scope supersedes the initial request for installation,
integration scripts and a verification enclosure. Do not install software,
configure the host, implement a runner or template, create an example design,
generate models, or modify existing designs in this delivery.

## Workflow selection

At the start of each future spec-plan for a new design in this repository, ask
whether the user wants OpenSCAD or FreeCAD before authoring that design's SPEC.
Honor an explicit selection already supplied for that design without asking
again. Record the selection in its SPEC and PLAN. Existing-design modifications
retain their existing CAD system unless the user explicitly requests migration.
Repository workflow documentation work itself does not require a CAD selection.

OpenSCAD retains its existing source, render, reference-model and validation
rules. FreeCAD receives its own applicable rules rather than requirements to
produce a single SCAD file or invoke OpenSCAD.

## FreeCAD project convention

Each future FreeCAD design uses one independent project directory under
`designs/<project_name>/` with this default layout:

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

This is the repository's convention, not a claimed mandatory FreeCAD filesystem
standard. Future project implementations create these files as appropriate;
this delivery documents them only. Keep source modules, build scripts,
generated models, exports, staging and execution logs within their project.
Centralize parameters and reuse component modules without duplicating geometry
logic. Modify only relevant modules when maintaining a design.

Use one native `.FCStd` assembly document by default, with meaningful groups and
separate PartDesign bodies for physical components. A document containing the
assembly does not itself require an assembly solver or joints. Multiple documents
require a documented design-specific reason. Python is the authoritative design
definition; explain that manual GUI changes must be reflected in source to
survive a regeneration. Native GUI editability remains required.

Before implementation or amendment work continues against an existing FreeCAD
project, check whether its `.FCStd` document has changed since the last verified
source-generated build. Future projects must maintain sufficient build provenance
to make that check; file timestamps alone do not establish source equivalence.
If the document has changed independently of source, or equivalence cannot be
established, pause affected work and ask the user whether to keep the edited
document's changes before continuing. Amendment authorization does not waive
this preservation question. Do not overwrite the document, regenerate over it,
or assume permission to discard edits.

If the user chooses to keep the edits, preserve the edited document and reconcile
its changes into the authoritative Python/parameter source before regeneration.
Do not promise automatic conversion of arbitrary GUI feature-tree edits into
maintainable Python. If the user explicitly chooses to discard them, proceed
from source under that instruction. Build any reconciliation candidate separately
and validate it before replacing the preserved model. Missing ability to inspect
or reconcile chosen edits blocks affected work; it never permits silent loss.

## Native editable modeling

Require the native FreeCAD Python API, constrained Sketcher sketches and native
PartDesign features such as Pad, Pocket, Hole and Fillet where appropriate.
Preserve meaningful feature names/history, named dimensions and centralized
parameters; use expressions or spreadsheet aliases when appropriate. Do not
substitute static `Part::Feature` solids or mesh objects for editable native
features. STL and STEP are supplementary outputs, never the editable master.

## Future execution and validation

Builds, validation and exports run in Linux inside WSL using a Linux FreeCAD
runtime. Windows FreeCAD is optional for opening and editing `.FCStd` files,
not a dependency for automated execution. Do not assume ordinary WSL Python can
import FreeCAD. Inspect available runtime/version/interfaces before choosing
the project's documented command; prefer supported non-interactive execution.
Any future installation or system-wide configuration requires user permission.
Check cross-version compatibility before promising Windows interoperability.

Each future project documents a single complete build command and a validation
command. Require actual FreeCAD execution, captured logs/errors/exit status,
recompute and failed-feature diagnostics, sketch constraint health, non-null
valid shapes and expected nonempty component bodies. Save and reopen the native
document to validate persistence. Report missing runtime or GUI evidence
truthfully; parsing Python alone cannot establish a successful CAD build.

Build into staging and publish only validated outputs, preserving a previously
valid model on failure. Generate a native `.FCStd`, separate STL exports for
independently printable parts, and support STEP export. Validate repeat builds
and a representative parameter change when implementing a future project.
Generated artifacts remain outside source control unless that project's approved
PLAN explicitly permits them. No generated artifacts are produced here.

## Hard P2S manufacturing boundary

For both CAD systems, do not accept a printable part or plate layout exceeding
the Bambu Lab P2S nominal build volume of **256 × 256 × 256 mm (X/Y/Z)**.
Check bounding extents in the actual intended print orientation, including
supports, brim and other manufacturing additions when specified or available.
Account for active slicer/profile exclusions and required clearances; nominal
envelope fit alone does not prove usable slicer fit. If fit cannot be established,
do not label it confirmed printable.

An oversized requested part must be flagged before design approval. Obtain a
user-selected reduction, orientation change or split into independently printable
parts; never silently scale or split it. Larger assembled products are allowed
only when each manufacturing unit fits individually. Multiple plates may be used;
each individual plate must fit. Do not introduce a blanket exception through
ordinary design approval. Preserve existing first-layer and stable-orientation
rules, AMS 2 Pro compatibility and the distinction between CAD, slicer and
physical evidence. This prospective policy does not revise existing geometry.

## Preservation and regression boundaries

Preserve all existing designs and the content/status of earlier approved
`specs/SPEC-wardrobe-rod.md`, `specs/PLAN-wardrobe-rod.md`,
`specs/SPEC-nested-bank-safe.md`, `specs/PLAN-nested-bank-safe.md`,
`specs/SPEC-shed-ventilation.md` and `specs/PLAN-shed-ventilation.md`.
Those describe separate OpenSCAD designs; this work adds workflow guidance and
a future size gate without recalibrating or migrating them.

No hardware measurements or example dimensions are used in this change. Future
design specifications must distinguish supplied measurements from chosen CAD
dimensions and record manually entered dimensions, for either CAD system.

## Acceptance and documentation

- Only `AGENTS.md` and `README.md` change in the delivered implementation.
- Both explain selection, project layout, native modeling, source authority,
  WSL execution, prerequisites, generation/validation/export expectations,
  artifact policy and hard P2S limits consistently.
- Both require the user preservation decision before continuing implementation
  or amendments when an existing native document has independent or uncertain
  edits, including truthful handling of missing build provenance.
- Existing OpenSCAD guidance remains applicable without imposing it on FreeCAD.
- No installation, model generation or claimed runtime verification occurs.
- Review the documentation against these requirements and run `git diff --check`.
  Unit tests and conventional test-first work are not applicable and prohibited.
  CAD renders, slicer checks and physical prints are not applicable to this
  documentation-only change.

## Research references

- Official FreeCAD headless execution:
  https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Headless_FreeCAD.md
- Official document structure:
  https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Document_structure.md
- Official shape API:
  https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TopoShape_API.md
- Manufacturer P2S build volume:
  https://blog.bambulab.com/the-icon-redefined-meet-the-p2s-a-completely-reengineered-version-of-the-ultra-productive-p1-series/

Environment inspection found Ubuntu 24.04 WSL, no FreeCAD command on PATH and
Windows FreeCAD files under `C:\Program Files\FreeCAD 1.1`. These are inspection
observations, not installation or execution acceptance for a future project.
