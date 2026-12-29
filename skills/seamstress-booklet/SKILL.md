---
name: seamstress-booklet
description: Assemble a separate, reproducible seamstress booklet (Markdown + PDF) per dress from spec, patterns, embroidery and illustrations.
---

# Seamstress Booklet

Assemble a separate, reproducible seamstress booklet (Markdown + PDF) per dress from spec, patterns, embroidery and illustrations.

## When to use
Use within the multicultural dress repo structure (`designs/SPEC.md` is the source of truth;
`references.md`, `DECISIONS.md`, `patterns/`, `embroidery/`, `illustrations/`, `mesh/`, `booklets/`).
If another file disagrees with SPEC, SPEC wins until the owner approves a change in `DECISIONS.md`.

## Workflow
1. Read SPEC fully, plus references, DECISIONS, patterns README/yardage/verification, embroidery README/verification, illustration prompts/inspection, mesh README.
2. Build with a generator script (booklets/build_booklets.py, reportlab + cairosvg) so MD and PDF share one content source.
3. Include: cover (watercolour front), contents, story + cultural references with sources and substitutions, views, piece-by-piece, palette hex table with swatches, shopping list (organic, gsm, yardage), measurements/ease, pattern index with paths, embroidery charts as images + placement, construction order, fitting/movement/safety, care, caveats, sources.
4. Flag every SPEC-vs-pattern/chart/illustration discrepancy prominently; never silently harmonise.
5. Verify PDFs with pypdf (pages, text extraction), file sizes, and a rendered cover/chart page; write booklets/VERIFICATION.md.

## Checklists
- [ ] Read SPEC (and the relevant upstream files) fully before starting; note the version/state you worked from.
- [ ] State assumptions explicitly; distinguish sourced facts, estimates and inventions.
- [ ] Keep names/slugs, hexes, tier/ribbon/stripe order and lacing colours exactly as SPEC fixes them.
- [ ] Child first: modest, soft construction, no stiff corsetry/boning/waist reduction, movement and twirl, safe closures/cords/trims.
- [ ] Write only in your assigned directory; hand off via README/VERIFICATION files, not chat memory.
- [ ] Verify mechanically where possible (scripts, counts, dimensions, text extraction) and visually where it matters.

## Quality gates
- 10-16 pages, page numbers, readable type
- All six views embedded
- Charts rendered legibly
- Discrepancies flagged in-booklet
- Reproducible from script

## Anti-fabrication rules
- Never invent measurements, sources, stitch counts, yardage or test results; compute or cite them, or label them estimates/assumptions.
- Never claim a garment was sewn/fitted, a mesh printed, or an illustration stitch-accurate unless it was.
- Flag discrepancies between workstreams prominently instead of silently fixing one side.
- Credit named regions/communities; state fusion and substitutions plainly.
