---
name: embroidery-charting
description: Create counted cross-stitch charts, true-size transfer outlines and placement diagrams aligned to the design spec.
---

# Embroidery Charting

Create counted cross-stitch charts, true-size transfer outlines and placement diagrams aligned to the design spec.

## When to use
Use within the multicultural dress repo structure (`designs/SPEC.md` is the source of truth;
`references.md`, `DECISIONS.md`, `patterns/`, `embroidery/`, `illustrations/`, `mesh/`, `booklets/`).
If another file disagrees with SPEC, SPEC wins until the owner approves a change in `DECISIONS.md`.

## Workflow
1. Extract motif grammar from SPEC: motif, finished size, stitches, palette hexes, placement, grading (+15%/+35%).
2. Design original arrangements in the named technique; credit community origins; never copy a specific community garment.
3. Generate charts (colour blocks + symbols, grid, bold every 10, legend with thread codes as colour reference) and true-size transfer SVGs.
4. Make a placement.svg per dress with finished sizes; state base fabric (14ct Aida / 28ct linen over 2) and strand count.
5. Verify: grid rectangular, symbols in palette, cm = sts/count, symmetry, tile edges/repeats, stitch-block counts; publish VERIFICATION.md.
6. Document scaling for other sizes, materials, care, and any brief-vs-SPEC motif divergence.

## Checklists
- [ ] Read SPEC (and the relevant upstream files) fully before starting; note the version/state you worked from.
- [ ] State assumptions explicitly; distinguish sourced facts, estimates and inventions.
- [ ] Keep names/slugs, hexes, tier/ribbon/stripe order and lacing colours exactly as SPEC fixes them.
- [ ] Child first: modest, soft construction, no stiff corsetry/boning/waist reduction, movement and twirl, safe closures/cords/trims.
- [ ] Write only in your assigned directory; hand off via README/VERIFICATION files, not chat memory.
- [ ] Verify mechanically where possible (scripts, counts, dimensions, text extraction) and visually where it matters.

## Quality gates
- Finished sizes match SPEC motif sizes
- Tileable bands actually tile
- Transfers true size at 100%
- Thread colours match SPEC hexes under daylight
- Divergences flagged, not hidden

## Anti-fabrication rules
- Never invent measurements, sources, stitch counts, yardage or test results; compute or cite them, or label them estimates/assumptions.
- Never claim a garment was sewn/fitted, a mesh printed, or an illustration stitch-accurate unless it was.
- Flag discrepancies between workstreams prominently instead of silently fixing one side.
- Credit named regions/communities; state fusion and substitutions plainly.
