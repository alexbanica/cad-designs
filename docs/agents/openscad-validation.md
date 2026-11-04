# OpenSCAD agent validation

[Root AGENTS.md](../../AGENTS.md) governs modeling, manufacturing, artifacts and
scope. Read applicable local instructions and the [design guide](../../README.md)
for parameters, fit constraints and design-specific checks before execution.
README commands are user examples; they do not expand this agent procedure.

## Execution boundary

Use OpenSCAD 2021.01-compatible source. Only render `printable_layout` and
`assembly`, with electronic components excluded. Inspect source to identify the
actual electronics toggles; do not assume a universal variable name. If a design
cannot provide an allowed view, report the limitation rather than running another
mode. OpenSCAD is available for scoped local geometry inspection; stop any render
that exceeds 15 seconds. Keep previews and mesh inspection artifacts under `/tmp`;
do not add generated exports to source control unless explicitly approved.

Use this bounded shell pattern after replacing the source and required `-D`
overrides with verified design-specific values (the placeholders are not runnable):

```sh
QT_QPA_PLATFORM=offscreen timeout -k 1s 13s openscad \
  -o /tmp/cad-validation-layout.csg \
  -D 'render_mode="printable_layout"' <verified-electronics-off-overrides> <source.scad>
```

Use the same bound for assembly and mesh/preview exports. Capture exit status and
logs; timeout, assertion/error output or missing output is unsuccessful. Inspect
messages even after exit zero. Do not repeat or extend an over-budget render;
report missing evidence and use a smaller in-scope check if useful.

## Geometry and evidence

Select bounded checks from changed geometry and approved acceptance criteria.
Inspect assertions, connectivity, alignment, clip engagement, pod attachment,
holes, cutouts and wall continuity where relevant. CSG generation establishes
parsing/evaluation only; use appropriate mesh or visual inspection for geometry
claims, within the same allowed modes and budget.

Apply root P2S bounds in actual print orientation and assess each first-layer
island, its footprint, early growth and connection height. Include specified
manufacturing additions and available profile exclusions. Report checks, command
inputs, logs, inspected outputs, dimensions and limitations. Renders supplement
source inspection; they do not prove physical measurement, fit, material behavior,
slicer toolpaths, adhesion or successful prints. Keep CAD, slicer and physical
results separate, and mark unavailable evidence pending.

Run `git diff --check` and, for staged changes, `git diff --cached --check`.
Unit tests and conventional test-first work remain prohibited. Update the design
README when parameters, modes, printing guidance or validation limits change;
keep shared agent execution instructions here instead of copying them there.
