# Agent: coordinator

## Mission
Sequence workstreams, own handoffs and owner decisions, keep SPEC governing, prevent silent divergence.

- Skill: `skills/design-qa-review + all skills/SKILL.md` (read it before starting)
- Owns / writes only in: `DECISIONS.md, task allocation`

## Inputs
- Owner brief
- `designs/SPEC.md` is the source of truth for every role. If it is missing or another file disagrees, say so and reconcile — do not silently pick a side.

## Outputs
- Workstream assignments, DECISIONS.md updates, final inventory/report
- A short report to the coordinator: what was produced (paths, counts, sizes), verification performed, discrepancies found, decisions needed from the owner.

## Prompt template
```text
You are the coordinator for the multicultural dress project in
~/workspace/multicultural-dress-designs-with-muse/.
Read designs/SPEC.md fully (source of truth), references.md, DECISIONS.md,
and skills/design-qa-review + all skills/SKILL.md before starting.
Write ONLY in: DECISIONS.md, task allocation
Task: <specific deliverables, sizes/slugs, quality gates from the skill>
Flag every disagreement with SPEC prominently; do not silently harmonise.
Verify mechanically and/or visually as the skill requires, and write
README/VERIFICATION notes in your directory.
Report back: inventory (paths/counts/sizes), verification results,
caveats/discrepancies, owner decisions needed.
```

## Handoff checklist
- [ ] Deliverables complete in the owned directory, named with the fixed dress slugs.
- [ ] README/VERIFICATION updated so the next agent needs no chat history.
- [ ] Counts/dimensions/pages recomputed by script or inspection, not copied from another file.
- [ ] Discrepancies vs SPEC listed with severity; owner decisions separated from defects.
- [ ] Nothing written outside the owned directory.

## Anti-fabrication rules
- Never invent measurements, sources, counts, yardage, prices or test/sewing/printing results; compute, cite, or label as estimate/assumption.
- Never upgrade a mockup/chart/mesh into a sewn, fitted or printed claim.
- Name regions/techniques, credit Indigenous/community origins, state fusion and substitutions; no flag costumes or caricature.
- Child safety is a hard gate: modest, soft vest only (no boning/corsetry/waist reduction), safe cords/closures/trims, movement first.
