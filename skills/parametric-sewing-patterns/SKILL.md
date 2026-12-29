---
name: parametric-sewing-patterns
description: Draft parametric, true-scale SVG sewing patterns per dress and size, with yardage and verification.
---

# Parametric Sewing Patterns

Draft parametric, true-scale SVG sewing patterns per dress and size, with yardage and verification.

## When to use
Use within the multicultural dress repo structure (`designs/SPEC.md` is the source of truth;
`references.md`, `DECISIONS.md`, `patterns/`, `embroidery/`, `illustrations/`, `mesh/`, `booklets/`).
If another file disagrees with SPEC, SPEC wins until the owner approves a change in `DECISIONS.md`.

## Workflow
1. Read SPEC fully first; if SPEC is absent, state the assumed framework in patterns/README.md and reconcile later.
2. Encode sizes/ease/gather ratios/tier fractions as parameters in generate_patterns.py; draft each size independently, not by scaling.
3. Emit mm-true SVG: cutting line, stitch line (10 mm allowance), grainline, notches, label (piece/size/cut qty/fabric), 50x50 mm calibration square, fold/panel notes.
4. Split wide tiers into sewable panels; label panel counts. Include waistband, sash/apron/ties; note missing facing/lining pieces honestly.
5. Compute yardage.csv (area/packing method stated, fabric width, rounding) and README printing/tiling/construction/grading notes.
6. Run verify_patterns.py: units, calibration, closed paths, dimensions vs intent, tier sums, panel maths; publish VERIFICATION.md.

## Checklists
- [ ] Read SPEC (and the relevant upstream files) fully before starting; note the version/state you worked from.
- [ ] State assumptions explicitly; distinguish sourced facts, estimates and inventions.
- [ ] Keep names/slugs, hexes, tier/ribbon/stripe order and lacing colours exactly as SPEC fixes them.
- [ ] Child first: modest, soft construction, no stiff corsetry/boning/waist reduction, movement and twirl, safe closures/cords/trims.
- [ ] Write only in your assigned directory; hand off via README/VERIFICATION files, not chat memory.
- [ ] Verify mechanically where possible (scripts, counts, dimensions, text extraction) and visually where it matters.

## Quality gates
- Calibration square exact
- Tier lengths sum to SPEC skirt length
- Piece set matches SPEC pieces/tiers
- Assumed measurements listed
- Known simplifications (sleeve cap, curves) disclosed

## Anti-fabrication rules
- Never invent measurements, sources, stitch counts, yardage or test results; compute or cite them, or label them estimates/assumptions.
- Never claim a garment was sewn/fitted, a mesh printed, or an illustration stitch-accurate unless it was.
- Flag discrepancies between workstreams prominently instead of silently fixing one side.
- Credit named regions/communities; state fusion and substitutions plainly.
