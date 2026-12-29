---
name: dress-mesh-printing
description: Build stylised solid dress-form meshes (STL/OBJ) for 3D printing from a dress spec, with honest limitations.
---

# Dress Mesh Printing

Build stylised solid dress-form meshes (STL/OBJ) for 3D printing from a dress spec, with honest limitations.

## When to use
Use within the multicultural dress repo structure (`designs/SPEC.md` is the source of truth;
`references.md`, `DECISIONS.md`, `patterns/`, `embroidery/`, `illustrations/`, `mesh/`, `booklets/`).
If another file disagrees with SPEC, SPEC wins until the owner approves a change in `DECISIONS.md`.

## Workflow
1. Read SPEC silhouette/palette; decide scale (e.g. 1:4, 220 mm tall), units (mm), front direction, flat base.
2. Generate parametric meshes (generate_meshes.py): tier steps, vest/apron/sash relief, per-vertex colours in OBJ, geometry-only STL.
3. Verify: watertight/closed, dimensions, triangle counts, colour presence; publish VERIFICATION.md.
4. Write README: limitations first (solid form, not cloth/pattern/wearable), printer fit, orientation, supports, infill/material estimates, resin hollowing, painting/multicolour caveats.
5. Flag any palette/silhouette divergence from SPEC.

## Checklists
- [ ] Read SPEC (and the relevant upstream files) fully before starting; note the version/state you worked from.
- [ ] State assumptions explicitly; distinguish sourced facts, estimates and inventions.
- [ ] Keep names/slugs, hexes, tier/ribbon/stripe order and lacing colours exactly as SPEC fixes them.
- [ ] Child first: modest, soft construction, no stiff corsetry/boning/waist reduction, movement and twirl, safe closures/cords/trims.
- [ ] Write only in your assigned directory; hand off via README/VERIFICATION files, not chat memory.
- [ ] Verify mechanically where possible (scripts, counts, dimensions, text extraction) and visually where it matters.

## Quality gates
- Mesh closed and correctly scaled
- Limitations stated before guidance
- Print settings realistic (not 100% solid)
- Colour route tested/described accurately

## Anti-fabrication rules
- Never invent measurements, sources, stitch counts, yardage or test results; compute or cite them, or label them estimates/assumptions.
- Never claim a garment was sewn/fitted, a mesh printed, or an illustration stitch-accurate unless it was.
- Flag discrepancies between workstreams prominently instead of silently fixing one side.
- Credit named regions/communities; state fusion and substitutions plainly.
