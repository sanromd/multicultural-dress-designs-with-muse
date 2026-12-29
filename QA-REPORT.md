# QA report — first draft (2026-12-29)

## Verification performed

- **Patterns:** generator + verifier run; 117 SVGs, mm units, 50×50 mm
  calibration square exact, closed cutting/stitch paths, bounding boxes
  within 1.5 mm of intended, tier lengths sum to skirt length, panel
  widths multiply to tier totals. Curved pieces rendered and eyeballed.
  Detail: `patterns/VERIFICATION.md`.
- **Embroidery:** 51/51 checks — rectangular grids, symbols in palette,
  cm sizes recomputed from stitch counts, symmetry, guarda repeat tiles
  with identical edge columns, SVG stitch-block counts equal grid counts.
  Charts rendered to PNG and inspected visually (legend overlap found and
  fixed, then re-rendered). Detail: `embroidery/VERIFICATION.md`.
- **Illustrations:** every image inspected against the design framework;
  one regeneration (poland-mexico top view). Prompts + per-image notes in
  `illustrations/PROMPTS-1-2.md`, `PROMPTS-3-4.md`. Images compressed to
  JPG ≤1000 px wide for repo storage.
- **Meshes:** trimesh reload of STL + OBJ; all 4 watertight, consistent
  winding, Euler 2, zero degenerate triangles, 44,928–45,312 triangles,
  220 mm tall (1:4). Detail: `mesh/VERIFICATION.md`.
- **Booklets:** 15/15/16/16 pages; pypdf text extraction (~25k chars each,
  all sections + hexes); pattern/embroidery indexes checked against the
  file trees; cover + chart pages rendered and inspected.
  Detail: `booklets/VERIFICATION.md`.

## Known rough spots / mismatches (flagged, not hidden)

1. **poland-mexico pattern is 2-tier; SPEC designs 4 alternating tiers.**
   Booklet gives a 4-tier rectangle re-draft method; generator needs a
   config change in the second pass.
2. **Skirt lengths:** patterns 42/50/66 cm vs SPEC 42/48/62 cm (5T agrees).
   Waist/hip assumptions also differ slightly between SPEC and patterns.
3. **Illustrations vs SPEC:** Dress 1 teal tier / square yoke / brown shoes
   vs SPEC warm-white-celeste-ivory tiers, round neck, navy shoes; Dress 3
   ~6 skirt bands vs 4 tiers; Dress 4 tan lacing, full-length apron vs
   shortened; top-down views for Dress 4 / photo-tops are high-angle
   twirls, not strict plan view; embroidery in images is stylised, not
   countable stitch-by-stitch (charts are the stitch authority).
4. **Embroidery:** Polish sprig is poppy/cornflower/wheat vs SPEC layered
   roses; yoke chart is the central spray only (full 5-flower arc = repeat/
   extend); cornflower blue would break poland-mexico's celeste-free rule.
5. **Patterns:** sleeve cap is a simplified gathered dome (toile first);
   no facing/lining/modesty-panel/lappet/petticoat pieces; sash ~8 cm vs
   SPEC 6 cm; yardage is area-based, not a nested layout.
6. **Meshes:** stylised solid forms — apron/vest/sash are relief + colour,
   no drape simulation, no sleeves; colours approximate, not for cutting.
7. **Not checked:** sewn fit (no sample exists), real fabric dye matching,
   print colour accuracy, PDF/A, child wear-testing, Indigenous guarda
   consultation (see DECISIONS.md — original motif, credited; commission
   Indigenous weavers if ever sold).
8. **Binary push limitation:** GitHub connector snapshot push is UTF-8
   only; JPG/PDF/STL binaries are in the local workspace copy and
   regenerable from pushed sources, but may not be in the GitHub copy.
   A normal `git push` from a credentialed checkout would include them.

## Suggested second pass

Resolve DECISIONS D1–D11 with Damian; lock SPEC; fix poland-mexico tiers +
skirt lengths in the pattern generator; align Dress 1/3/4 illustrations to
SPEC (regenerate); extend yoke embroidery arc; add petticoat/lining pieces;
toile at 5T and correct measurements from the wearer.
