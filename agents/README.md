# Agents — multicultural dress project

Nine roles, each with a matching skill in `../skills/`. `designs/SPEC.md` is the
single source of truth; every agent writes only in its own directory and hands
off through README/VERIFICATION files.

| Agent | Skill | Owns |
|---|---|---|
| [researcher](researcher.md) | cultural-garment-research | `references.md` |
| [designer](designer.md) | dress-design-spec | `designs/SPEC.md`, `DECISIONS.md` |
| [pattern-maker](pattern-maker.md) | parametric-sewing-patterns | `patterns/` |
| [embroidery-charter](embroidery-charter.md) | embroidery-charting | `embroidery/` |
| [illustrator](illustrator.md) | fashion-illustration-briefing | `illustrations/` |
| [mesh-builder](mesh-builder.md) | dress-mesh-printing | `mesh/` |
| [booklet-editor](booklet-editor.md) | seamstress-booklet | `booklets/` |
| [qa-reviewer](qa-reviewer.md) | design-qa-review | read-only report |
| [coordinator](coordinator.md) | all | allocation, `DECISIONS.md`, final report |

## End-to-end workflow: creating a new dress design

Reuse this repo structure (one slug per dress, e.g. `argentina-mexico`):

1. **Brief (owner + coordinator).** Fix pairing(s), wearer (age/sizes/build), use
   (parades/cultural afternoons), fibres, modesty, safety and movement constraints.
   Allocate directories; agree that SPEC will govern.
2. **Research (researcher).** Write `references.md`: per tradition — region/community,
   garment/technique, sources with URLs, borrowed elements, child adaptations,
   anti-caricature notes, Indigenous/community credit and commission routes.
3. **Design (designer).** Write `designs/SPEC.md`: sizes/body measurements (sourced,
   assumptions flagged), ease/grading, palette hexes, shared construction/fabrics/
   closures/embroidery grammar, then piece-by-piece per dress (blouse, vest, each
   skirt tier with height/hex/ribbon order, sash/apron, petticoat, shoes/hair) and
   consistency rules. Log owner decisions in `DECISIONS.md` (decision, why, alternative,
   flip cost, blocking?). Get owner confirmation on palette/motifs before downstream lock.
4. **Parallel production** (each reads SPEC fully, writes only in its directory):
   - pattern-maker → `patterns/<slug>/<size>/*.svg` + generator/verifier + `yardage.csv`
   - embroidery-charter → `embroidery/<slug>/*.svg` (charts, transfers, placement)
   - illustrator → `illustrations/<slug>/` watercolour front/back/top + photo front/side/top, prompts + inspection
   - mesh-builder → `mesh/<slug>.stl/.obj` + print README (optional workstream)
   Each publishes README + VERIFICATION with recomputed counts/dimensions.
5. **Booklets (booklet-editor).** One seamstress booklet per dress
   (`booklets/<slug>.md` + `.pdf` via `booklets/build_booklets.py`): cover, contents,
   story/references, views, piece-by-piece, palette, shopping list, measurements,
   pattern index, embroidery charts/placement, construction, fitting/safety, care,
   caveats, sources. Flag every SPEC-vs-artefact discrepancy in the booklet.
6. **QA (qa-reviewer).** Consistency matrix across all workstreams (names, sizes,
   hexes, orders, lacing, motif sizes), child-safety and authenticity gates,
   mechanical + visual verification. Ranked discrepancy list; owner decisions separated.
7. **Resolve and lock (coordinator + owner).** Fix defects in the owning workstream
   (never silently edit another's files), record approved changes in `DECISIONS.md`
   and SPEC, regenerate downstream artefacts, re-verify. Only then cut fabric —
   toile first, measurements verified against the wearer.

## Rules for every agent
- SPEC wins on conflict until the owner approves a change in `DECISIONS.md`.
- Write only in your assigned directory; hand off via files, not chat memory.
- No fabricated measurements, sources, counts or results; estimates labelled.
- Fusion stated as fusion; regions named; Indigenous origins credited.
- Child first: modest, soft construction, no corsetry/boning, safe trims/cords, twirl.
