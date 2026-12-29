---
name: fashion-illustration-briefing
description: Brief and inspect fashion illustrations/mockups (watercolour and photo) that faithfully show a spec'd garment on a child.
---

# Fashion Illustration Briefing

Brief and inspect fashion illustrations/mockups (watercolour and photo) that faithfully show a spec'd garment on a child.

## When to use
Use within the multicultural dress repo structure (`designs/SPEC.md` is the source of truth;
`references.md`, `DECISIONS.md`, `patterns/`, `embroidery/`, `illustrations/`, `mesh/`, `booklets/`).
If another file disagrees with SPEC, SPEC wins until the owner approves a change in `DECISIONS.md`.

## Workflow
1. Write prompts from SPEC verbatim: pieces, tier order/heights, ribbon order, stripe repeat, hexes, lacing colour, vest ground, shoes, proportions (head ~1/6 height at 5T), modesty, no makeup/heels.
2. Generate front first; use it as reference for back/side/top to keep girl/dress/scale consistent; plain background, no text/props.
3. Inspect every image visually against a SPEC checklist (piece inventory, colours, order, limbs, modesty); regenerate only regenerate-worthy mismatches.
4. Save prompts + inspection notes (PROMPTS-*.md) listing remaining minor mismatches honestly.
5. State AI limits: embroidery/weave stylised, colours not to be sampled, mockup is not a sewn sample.

## Checklists
- [ ] Read SPEC (and the relevant upstream files) fully before starting; note the version/state you worked from.
- [ ] State assumptions explicitly; distinguish sourced facts, estimates and inventions.
- [ ] Keep names/slugs, hexes, tier/ribbon/stripe order and lacing colours exactly as SPEC fixes them.
- [ ] Child first: modest, soft construction, no stiff corsetry/boning/waist reduction, movement and twirl, safe closures/cords/trims.
- [ ] Write only in your assigned directory; hand off via README/VERIFICATION files, not chat memory.
- [ ] Verify mechanically where possible (scripts, counts, dimensions, text extraction) and visually where it matters.

## Quality gates
- Tier/ribbon/stripe order correct
- No extra/missing pieces
- Child proportions, modest, anatomically correct
- Mismatches listed per dress
- SPEC, not picture, governs sewing

## Anti-fabrication rules
- Never invent measurements, sources, stitch counts, yardage or test results; compute or cite them, or label them estimates/assumptions.
- Never claim a garment was sewn/fitted, a mesh printed, or an illustration stitch-accurate unless it was.
- Flag discrepancies between workstreams prominently instead of silently fixing one side.
- Credit named regions/communities; state fusion and substitutions plainly.
