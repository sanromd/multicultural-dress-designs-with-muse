# Multicultural Dress Designs with Muse

First-draft design package for four children's dresses combining traditional
garment elements from **Poland, Mexico and Argentina**, for parades and
cultural afternoons. Wearer: 4 years old, primary size **5T / 110 cm**,
graded **7T (~122 cm)** and **12T (~150 cm)**. Organic fibres only
(cotton / linen / wool), modest, movement/twirl first, soft laced vests —
no stiff corsetry.

> **Status: first draft for review.** Sew a toile first, verify the wearer's
> measurements, and read `DECISIONS.md` + each booklet's caveats section
> before cutting. Known mismatches between spec, patterns and illustrations
> are flagged in `QA-REPORT.md`, not hidden.

## The four dresses

| Dress | Combination | Signature pieces |
|---|---|---|
| [Pampa–Jalisco Twirl](booklets/argentina-mexico.md) | Argentina + Mexico | Oaxaca-floral blouse, 3-tier Jalisco ribbon skirt, guarda pampa sash + hem band |
| [Łowicz Pampa](booklets/argentina-poland.md) | Argentina + Poland | Linen blouse, soft black laced vest, Łowicz striped wool skirt, guarda + floral apron |
| [Kraków–Jalisco Garden](booklets/poland-mexico.md) | Poland + Mexico | Oaxaca-floral blouse, Polish-floral vest, alternating Łowicz-stripe / Jalisco-ribbon tiers, floral apron |
| [Three Homelands Fiesta](booklets/three-homelands.md) | Argentina + Poland + Mexico | Navy laced vest, one skirt tier per homeland, guarda sash, floral apron |

## Where things live

- `designs/SPEC.md` — single source of truth: sizes, palette hexes, every
  piece/tier/trim, embroidery motifs with stitch, colours, placement, sizes.
- `references.md` — authentic regional garment research with sources, what
  was borrowed, what was adapted for a child, anti-caricature notes.
- `DECISIONS.md` — design calls flagged for Damian's review (D1–D11).
- `booklets/<dress>.md` + `.pdf` — separate seamstress booklet per dress
  (story, illustrations, shopping list, measurements, pattern index,
  embroidery charts, construction, fitting, care, caveats).
  Rebuild with `booklets/build_booklets.py`.
- `illustrations/<dress>/` — watercolour/gouache front, back, top-down
  twirl + photorealistic mockup front/side/top (`.jpg`); exact prompts and
  inspection notes in `illustrations/PROMPTS-*.md`.
- `patterns/` — parametric generator + 117 editable true-scale SVG pattern
  pieces (4 dresses × 3 sizes), seam allowance, grainlines, notches,
  calibration square; yardage + verification included.
- `embroidery/` — real counted stitch charts (SVG, DMC legend, stitch
  counts), true-size transfer outlines, placement diagrams; generator +
  verification included.
- `mesh/` — stylised solid dress forms for 3D printing, STL + OBJ,
  1:4 doll scale (220 mm tall, units mm), verified watertight/manifold.
- `skills/` — 8 reusable SKILL.md playbooks; `agents/` — 9 agent role
  briefs + end-to-end workflow to create new designs.
- `QA-REPORT.md` — verification performed and what remains rough/unchecked.

## Regenerating

```sh
python3 patterns/generate_patterns.py     # SVG pattern pieces
python3 patterns/verify_patterns.py
python3 embroidery/generate_charts.py     # stitch charts
python3 mesh/generate_meshes.py           # STL/OBJ (numpy; trimesh optional)
python3 booklets/build_booklets.py        # MD + PDF (reportlab, cairosvg)
```

## Binary assets note

Illustration JPGs, booklet PDFs and STL meshes are binary. The GitHub
connector snapshot-push route used for this repo accepts UTF-8 files only,
so binaries may be absent from the GitHub copy while present in the local
workspace copy; everything needed to regenerate them (prompts, generators,
Markdown sources, OBJ meshes) is text and is pushed. See `QA-REPORT.md`.
