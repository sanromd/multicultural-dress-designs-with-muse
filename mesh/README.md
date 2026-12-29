# Multicultural dress meshes — stylised solid dress forms for 3D printing

Four printable meshes, one per design. **Read the limitations first:**
these are stylised *solid* dress forms (like a miniature mannequin wearing
the silhouette), not cloth, not a sewing pattern, and not a hollow garment
a doll can wear.

| File | Design | Size at 100% (X × Y × Z, mm) |
|---|---|---|
| `argentina-mexico.stl` / `.obj` | Fitted celeste bodice + wide 3-tier flared skirt (celeste / ivory / magenta tiers, marigold hem + waistband) | 182.9 × 173.8 × 220.0 |
| `argentina-poland.stl` / `.obj` | Black vest over ivory front + gathered celeste/ivory striped skirt + ivory apron panel with crimson border | 165.2 × 157.0 × 220.0 |
| `poland-mexico.stl` / `.obj` | Black vest over ivory front + 3-tier skirt (crimson / magenta / marigold) + apron panel | 174.6 × 165.9 × 220.0 |
| `three-homelands.stl` / `.obj` | Black vest + 3-tier skirt (celeste / crimson / magenta) + crimson/marigold sash band + apron panel | 178.8 × 169.8 × 220.0 |

The front of each dress (apron, blouse panel) faces **+Y**. The base is
flat, so each piece stands on its own hem.

## Scale

- **1:4 doll scale.** A 110 cm wearer is 27.5 cm tall at 1:4; the dress
  alone is about 22 cm, so every mesh is **220 mm tall**.
- Units are **millimetres** (STL is unitless; slicers default to mm — if
  yours imports it tiny or huge, it guessed inches/metres).
- 220 mm tall × ~165–183 mm wide fits taller printers (e.g. 256 mm-class
  beds) but **not** a 210 mm-height machine at 100%. Scale uniformly in
  the slicer: 50% gives a 110 mm dress and roughly 1/8 the material;
  75% gives 165 mm. Relief depths scale too (see below), so below ~40%
  the vest relief (1.2 mm at 100%) starts to disappear on a 0.4 mm nozzle.
  No pre-split version is provided; splitting at the waist (z = 126 mm)
  in the slicer is the cleanest cut if height is the only problem, and
  the waistband/sash hides the seam.

## Printing guidance (FDM)

- **Orientation:** upright, flat hem on the bed, exactly as exported.
  The skirt narrows as it rises and the tier steps step *inward*, so
  each layer is supported by the one below — **no supports needed** in
  this orientation. The only outward growth is the gentle bust curve,
  the sash bulge and the apron relief, all shallow.
- **Adhesion:** the flat base gives a large contact patch; a brim is
  optional insurance against warping on a 3–5 hour print, at the cost of
  trimming the hem trim. Glue stick / textured plate helps release.
- **Infill:** the mesh is a closed solid of 1.7–1.9 litres — do **not**
  print it 100% solid. 10–15% gyroid/grid infill with 3 walls is plenty
  for a display piece, roughly **400 g of PLA at 100%** (~50 g at 50%).
- **Layer height:** 0.2 mm is a good balance; 0.12–0.16 mm smooths the
  bodice curve and tier ledges if time allows.
- **Resin:** possible but heavy at full scale; hollow in the slicer
  (2–3 mm wall) and add drain holes in the flat base, and expect to
  support the tier ledges depending on orientation.

## Colour: multicolour printing and painting

- The **OBJ** files carry per-vertex colours (`v x y z r g b`) in the
  design palettes: celeste `#75AADB`, ivory, crimson, marigold, magenta,
  navy, black vest. The **STL** files are geometry-only (single colour).
- Slicer support for OBJ vertex colours varies: some (Orca/Bambu family)
  can turn them into a colour-painting guide, others ignore them
  entirely. Check the preview before assuming a multicolour print will
  come out coloured.
- **Reliable route — paint by height + front panel.** The colour zones
  are mostly horizontal bands, easy to paint in the slicer or by hand:
  - hem trim z 0–6 mm; skirt tiers z 6–44, 46–84, 86–126 mm
    (bottom → top, colours in the table above);
  - waistband z 126–132 mm (sash on `three-homelands`: z 128–142 mm,
    crimson with a marigold centre stripe z 133–137 mm);
  - bodice/vest z 132–220 mm, with the ivory front panel facing +Y;
  - apron: ivory front panel, roughly z 14–126 mm, crimson border —
    it stands 3 mm proud of the skirt, so it is easy to mask/paint;
  - `argentina-poland` skirt stripes run vertically (24 celeste/ivory
    stripes around), so that one is hand-painting or vertex-colour
    territory rather than height bands.
- **Hand-painting route:** print in ivory/white PLA, prime, and paint.
  The tier ledges, apron relief, vest relief (1.2 mm) and sash bulge
  (4.5 mm) act as physical guides for brush edges.

## Honest limitations

- **Stylised solid, no cloth drape simulation.** The skirt is a lofted
  surface of revolution with a sine "ruffle" undulation (strongest at
  tier hems; finer 24-fold gathers on `argentina-poland`). It suggests
  flare and gathers; it does not fold, pool, or move like fabric, and
  there are no sleeves, straps, neckline shaping beyond a flat capped
  top, seams, or fastenings.
- **Tiers are steps, not overlapping ruffles.** Each tier is a ledge in
  the profile (radius drops ~7 mm over a 2 mm rise), not a separate
  flounce hanging over the tier below. There is no under-tier shadow gap.
- **Apron, vest and sash are relief + colour, not separate parts.**
  They are smooth radial bumps (apron +3 mm, vest +1.2 mm, sash +4.5 mm)
  on the single surface. This was deliberate: separate intersecting
  shells or a torus sash would need a boolean union and risk
  non-manifold seams. The trade-off is that the apron has no free edge
  or ties, and the sash does not knot or hang.
- **Bodice is a strapless form.** Elliptical cross-section, narrowed
  waist, gentle bust, flat top cap at the neckline. It reads as a dress
  on a stand, not a body.
- **Colour boundaries** follow the vertex grid (192 segments around,
  rings every ~2 mm), so painted/printed boundaries are clean at band
  edges but the apron border and stripe edges step slightly on close
  inspection.

## Regenerating / tweaking

`generate_meshes.py` (numpy; trimesh optional, used for cross-checks if
present) rebuilds all four STL/OBJ pairs and `VERIFICATION.md`:

```sh
python3 generate_meshes.py
```

Profiles, tier heights, palettes, ruffle frequency/amplitude and relief
depths are plain data at the top of the script. Verification results
(watertight, manifold, volume, bounding box, triangle count) are in
[`VERIFICATION.md`](VERIFICATION.md).
