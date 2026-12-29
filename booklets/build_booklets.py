#!/usr/bin/env python3
"""Build seamstress booklets (Markdown + PDF) for the four multicultural dresses.

Source of truth: ../designs/SPEC.md. Supporting data read at build time:
../patterns/yardage.csv and the pattern/embroidery/illustration file trees.
Run:  /tmp/dress-venv/bin/python build_booklets.py   (from booklets/)
Requires: reportlab, cairosvg (embroidery SVG -> PNG), pypdf only for checks.
"""
import csv, os, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "booklets"
SIZES = ["110cm-5T", "122cm-7T", "150cm-12T"]

PALETTE = [
    ("Argentina celeste", "#75AADB", "Argentine blue; skirt tier, lacing, ribbons, stripes"),
    ("Deep navy", "#1E3A5F", "Vest alternative, stripe, guarda ground"),
    ("Ink (black-navy)", "#1A1E2E", "Kraków-style vest ground, guarda outline"),
    ("Warm white", "#FFFEF7", "Aprons, petticoat"),
    ("Ivory", "#FFF6E5", "Blouses (all dresses)"),
    ("Cream", "#F7E8C9", "Łowicz stripe, sash ground"),
    ("Polish crimson", "#B01E32", "Łowicz stripe, rose embroidery, lacing option"),
    ("Marigold", "#F2A900", "Jalisco ribbon, flower centres (cempasúchil reference)"),
    ("Sun-of-May gold", "#FCBF49", "Tiny embroidered sun accent only, never a flag"),
    ("Bougainvillea magenta", "#C2187A", "Jalisco ribbon, Oaxaca flowers"),
    ("Leaf green", "#2E7D4F", "Embroidery leaves/stems only, not a skirt field"),
    ("Terracotta", "#C65D3B", "Guarda accent / fileteado scroll accent, sparing"),
]

# Per-dress content distilled from designs/SPEC.md (which wins on conflict),
# references.md, patterns/README.md, embroidery/README.md, illustrations/PROMPTS-*.md.
DRESSES = {
"argentina-mexico": dict(
    title="Pampa–Jalisco Twirl", pair="Argentina × Mexico", num="Dress 1",
    story=("Argentina meets Mexico in motion: a Jalisco ribbon skirt built to twirl, held by a "
           "guarda pampa sash; the blouse carries Oaxaca flowers. Celeste runs through the ribbons "
           "so Argentina is present in every turn, not as a flag but as sky colour. No vest, no "
           "apron — the lightest, most dance-forward of the four (~500 g target at 5T)."),
    culture=[
        ("Jalisco ribbon skirt (traje de ranchera / Adelita), Jarabe Tapatío",
         "Tiered, very full skirt with horizontal grosgrain ribbon rows, engineered to be held out and twirled.",
         "Ribbon rows reduced and sewn flat; cotton grosgrain, not polyester satin; no sequin rows; below-knee/mid-calf length. This is a stage folklórico dress, not everyday dress and not a flag skirt."),
        ("China poblana blouse (Puebla) + San Antonino Castillo Velasco floral embroidery (Oaxaca)",
         "Ivory blouse with floral thread embroidery on the yoke/sleeves and lace edges; white petticoat (enagua) peeking at the hem.",
         "Matte cotton floss replaces silk/bead chaquira work; modest round neckline, back buttons; original flower arrangement in the named technique, no copied community blouse. The ribbon skirt is Jalisco, not china poblana — the names are kept separate."),
        ("Guardas pampas (Mapuche / Ranquel weaving, the Pampas)",
         "Mirrored geometric band: central diamond, stepped triangles, zigzag rails — on sash and hem so they rhyme.",
         "Original arrangement in guarda grammar, recoloured navy/celeste/cream/crimson/terracotta (traditional palettes are earthy/black/red/white and can carry coded meaning). Woven or embroidered, never a blurry print. Credit the Indigenous origin; if ever made for sale, commission/licence bands from Indigenous weavers."),
        ("Celeste and white; Sun of May",
         "Celeste #75AADB is Argentina's official sky blue; gold #FCBF49 appears only as a tiny 2.5 cm embroidered sun on a sash end.",
         "No flag replica, no chest emblem."),
    ],
    sources=[
        "Bard Graduate Center, Baile Folklórico Digital Exhibition — Jalisco: https://bailefolkloricodigitalexhibition.commons.bgc.bard.edu/jalisco/",
        "Oaxaca Auténtico, Traditional Clothing of Oaxaca: https://oaxacaautentico.com/en/blog/oaxaca-traditional-clothing-visual-guide/",
        "Lolo Mexican Mercadito, San Antonino embroidery: https://lolomercadito.com/blogs/news/san-antonino-town-of-flowers",
        "CRAFT Heritage, Ranquel Guarda Pampa Ikat Poncho Weaving: https://www.craftheritage.world/technique/ranquel-guarda-pampa-ikat-poncho-weaving-argentina",
        "Casa Fagliano, Guarda Pampa Belt (motif description): https://www.casafagliano.com/product/guarda-pampa-belt-gaucho-man/",
        "Flag of Argentina (colour scheme): https://en.wikipedia.org/wiki/Flag_of_Argentina",
    ],
    pieces=[
        ("Blouse", "Ivory #FFF6E5 organic cotton voile / cotton-linen, 100–120 gsm. Round neckline with 2 cm cotton lace edge, elbow puff sleeves with lace-trimmed band cuffs (no tight elastic), back opening with 3–4 large 15 mm corozo/wood buttons. Embroidery: 5 Oaxaca flowers (4 cm at 5T) in an arc across the chest yoke — magenta, crimson, marigold, celeste, magenta — joined by a green stem-stitch vine; 1 smaller flower (3 cm) on each sleeve head; scattered 1 cm buds. Satin-stitch petals, chain-stitch outline, French-knot centres; back the work with soft cotton voile."),
        ("Skirt — Tier 1 (top, 12 cm at 5T)", "Warm white #FFFEF7 organic cotton poplin 110–130 gsm, gathered. Ribbon rows sewn flat 1 cm above the tier hem: marigold 2.5 cm + magenta 1.5 cm cotton grosgrain. Ribbon colour order is fixed."),
        ("Skirt — Tier 2 (14 cm at 5T)", "Celeste #75AADB cotton poplin, gathered (ratio ≈1:1.6 onto Tier 1 in the pattern). Ribbons: warm white 2.5 cm + marigold 1.5 cm."),
        ("Skirt — Tier 3 (16 cm at 5T)", "Ivory #FFF6E5 cotton poplin, gathered (≈1:1.5 onto Tier 2); hem circumference target 240–280 cm at 5T. Ribbons: celeste 2.5 cm + magenta 1.5 cm. Below the ribbons, a 6 cm guarda pampa hem band (same motif/colours as the sash). If weight is a concern at 5T, embroider the band directly on the poplin rather than applying a woven band."),
        ("Guarda sash", "6 cm wide (SPEC), deep navy #1E3A5F ground, guarda band woven/embroidered in celeste, cream #F7E8C9, crimson, terracotta. Ties at the back in a bow; ends angled with 3 cm cotton fringe. Optional gold sun accent (2.5 cm) on one sash end — never chest centre. NOTE: the pattern sash finishes ≈8 cm wide; trim to 6 cm or accept the wider sash (see Caveats)."),
        ("Petticoat", "Warm white #FFFEF7 organic cotton voile, one gathered tier + cotton lace hem peeking 2 cm below Tier 3 (china poblana enagua reference). No stiff net/tulle. No pattern piece is supplied — draft as a gathered rectangle (waist ×1.8, skirt length −3 cm) per patterns/README."),
        ("Not in this dress", "No vest, no apron. Shoes (suggestion): navy flat Mary Janes, ankle strap, rubber sole; braid ribbons celeste + magenta."),
    ],
    fabrics=[
        ("Blouse", "Organic cotton voile / cotton-linen, ivory #FFF6E5", "100–120 gsm"),
        ("Skirt tiers 1–3", "Organic cotton poplin — warm white / celeste / ivory (buy per tier, see yardage note)", "110–130 gsm"),
        ("Sash + hem band", "Organic cotton poplin/canvas, deep navy ground (or woven guarda band)", "120–180 gsm"),
        ("Petticoat + embroidery backing", "Organic cotton voile, warm white", "80–110 gsm"),
    ],
    trims=[
        "Cotton grosgrain ribbon 2.5 cm: marigold, warm white, celeste — approx. tier circumference + 15 cm each at 5T (≈1.2 m / 1.7 m / 2.5 m; scale with size, buy a little extra).",
        "Cotton grosgrain ribbon 1.5 cm: magenta (×2 tiers), marigold — approx. 1.2 m + 2.5 m magenta, 1.7 m marigold at 5T.",
        "Cotton bobbin-look lace 2 cm, ivory/warm white: ≈2.5 m (neckline, cuffs, petticoat hem).",
        "3–4 corozo/wood buttons 15 mm; buttonhole elastic (organic cotton casing) ≈60 cm + 1 skirt button.",
        "Organic cotton embroidery floss, 1 skein each: magenta, crimson, marigold, celeste, leaf green, cream, navy, terracotta, sun gold (2 skeins crimson/green if making several dresses).",
        "Cotton fringe 3 cm for sash ends ≈15 cm, or knot the sash warp ends.",
    ],
    embroidery_note=("Counted-chart route: china-poblana-yoke-spray (63×29 sts, 11.4×5.3 cm at 14ct) is a compact "
                     "yoke spray, narrower than the SPEC 5-flower arc — centre it on the yoke or use the true-size "
                     "transfer outline and repeat/spread flowers to the SPEC arc. Guarda chart tiles in 2×2 blocks to "
                     "a 5.4 cm deep band, 8.7 cm repeat (SPEC sash 6 cm / hem 6 cm — add plain navy rails top and bottom "
                     "to reach 6 cm). Sun chart finishes 2.7 cm vs SPEC 2.5 cm; print/stitch slightly smaller if desired."),
    construction=[
        "Pre-wash and press all fabrics; test crimson/magenta floss for colourfastness on a scrap. Verify the child's measurements and make a blouse toile first (sleeve cap is simplified).",
        "Embroider the blouse yoke and sleeve heads BEFORE assembly, while pieces are flat; back with cotton voile. Mark the flower arc from centre front so it sits above the sash line.",
        "Blouse: join back pair leaving the button opening; shoulder seams; gather sleeve caps between notches and set sleeves; side seams (flat-felled or bound); lace neckline edge; band cuffs with lace; hem; buttons/buttonholes.",
        "Skirt tiers: join panels of each tier into loops; sew ribbon rows flat 1 cm above each tier hem (check colour order per tier!); apply/embroider the guarda hem band on Tier 3 below the ribbons; hem Tier 3 with a 4 cm deep facing for growth.",
        "Gather Tier 3 onto Tier 2, Tier 2 onto Tier 1 (two rows of gathering stitches, distribute evenly, seams at sides/back); gather Tier 1 to the curved waistband (body waist +2 cm) with internal buttonhole elastic; button closure.",
        "Sash: embroider/weave the guarda band, join halves, fold, sew, turn, press; angle the ends, add fringe and the optional sun accent; check finished width against SPEC 6 cm.",
        "Petticoat: gathered voile rectangle on a soft waistband/casing, lace hem 2 cm above the skirt hem (SPEC §3) — peeking below Tier 3 only if lengthened deliberately.",
        "Final fitting: twirl test, arms overhead, sit cross-legged, steps, toileting (skirt lifts, sash unties). Weigh the outfit (target ≈500 g, ≤650 g at 5T).",
    ],
    illustration_mismatch=("The illustrations were prompted before/without the final SPEC tier colours and differ from it: "
        "they show celeste / ivory / deep-teal tiers (SPEC: warm white / celeste / ivory), a square yoke (SPEC: round "
        "neckline), ribbons mainly magenta+marigold with a very thin celeste ribbon, guarda motif scale varying between "
        "sash/hem/top views, sash ends hanging at the side, and brown shoes (SPEC: navy). Sew to the SPEC text and palette, "
        "not to the pictures; use the pictures for silhouette and twirl only."),
),
"argentina-poland": dict(
    title="Łowicz Pampa", pair="Argentina × Poland", num="Dress 2",
    story=("Poland's striped wool and Kraków lacing meet Argentina's celeste and guardas. The Łowicz stripe palette is "
           "recoloured toward celeste (a blue-ground Łowicz variant, stated honestly); the apron is where the two "
           "geometries — Polish flowers, pampa diamonds — meet on white. The heaviest of the four in wool "
           "(≤750 g at 5T); a summer cotton-stripe substitute is specified."),
    culture=[
        ("Łowicz striped wool skirt (pasiaki), Łowicz region",
         "Vertically striped woven-wool skirt; stripe sequence/width historically identified parish/family; palettes moved red → orange → blue/green with aniline dyes.",
         "Lightweight wool 180–220 gsm (adult skirts use 3.5–6 m of heavy wool) or labelled summer substitute: woven-stripe organic cotton 150–170 gsm. Stripes woven or woven-look jacquard, vertical, never a photographic print. Our celeste/cream/crimson/navy set is a blue-ground variant recoloured toward celeste — not a museum replica, and not the orange-only 'tourist' palette."),
        ("Kraków (Bronowice/western Kraków) soft laced vest, gorset-inspired",
         "Sleeveless vest, narrow straps, front lacing, waist lappets, floral embroidery, soutache edging, worn over a whitework blouse.",
         "CRITICAL substitution: no stiff corsetry, no boning, no waist reduction. Soft lined vest, +4 cm chest / +5 cm waist ease over the blouse, celeste cord lacing over a modesty panel, stitched eyelets (no metal against skin). Beads/sequins/coral replaced by flat embroidery and cotton braid. Call it a soft laced vest, never a corset."),
        ("Polish floral embroidery + whitework blouse",
         "Rose-centred floral embroidery; white-on-ivory satin/eyelet-look bands at collar and cuffs.",
         "Motifs enlarged/simplified to read at parade distance (rose 4.5 cm); elbow sleeves with soft band cuffs, no starch."),
        ("Guardas pampas (Mapuche / Ranquel) + fileteado-inspired scroll (Buenos Aires)",
         "Guarda band across the apron; optional symmetrical S-scroll accent inspired by fileteado porteño painting (UNESCO-listed, 2015).",
         "Original guarda arrangement recoloured navy/celeste/cream/crimson, credited to Mapuche/Ranquel origin, woven/embroidered never printed. Fileteado is a painting tradition — the embroidery is inspired by it, with no lettering."),
    ],
    sources=[
        "Łowicz Folk Weaving (Striped Cloth): https://www.craftheritage.world/technique/owicz-folk-weaving-striped-cloth-poland",
        "USC Polish Music Center, Oberek costumes: https://polishmusic.usc.edu/research/dances/oberek",
        "Folk Costume & Embroidery, Costume of western Krakow region: https://folkcostume.blogspot.com/2013/05/costume-of-western-krakow-region.html",
        "Syrena Polish Folk Dance Ensemble, Łowicz / Krakowiak: https://www.syrenadancers.com/lowicz",
        "CRAFT Heritage, Ranquel Guarda Pampa: https://www.craftheritage.world/technique/ranquel-guarda-pampa-ikat-poncho-weaving-argentina",
        "UNESCO, filete porteño inscription: https://ich.unesco.org/en/decisions/10.COM/10.B.4",
    ],
    pieces=[
        ("Blouse", "Warm white/ivory organic linen-cotton 55/45, 130–150 gsm, pre-washed soft. Round neckline, elbow gathered sleeves; whitework (white-on-ivory satin + eyelet-look) 2 cm bands at collar and cuffs. No coloured embroidery on the blouse — vest and apron carry the colour. Back corozo buttons."),
        ("Soft vest (Kraków-inspired)", "Ink black-navy #1A1E2E organic cotton velvet (cotton pile) or cotton-linen canvas 220–260 gsm, fully lined in cotton voile; no interfacing stiffer than sew-in cotton muslin, no boning, no plastic. Narrow shoulder straps 3.5 cm at 5T; front lacing in celeste cotton cord through 5 pairs of stitched eyelets over an ivory modesty panel (blouse shows in the gap, never skin); 4 waist lappets (tabs 5 cm long) at front/sides; crimson cotton soutache edging. Embroidery: 1 Polish rose (4.5 cm) on each front panel, crimson/magenta petals, marigold centre dots, green leaves; small cream filler flowers (1.5 cm) along the neckline edge; back centre single rose + optional fileteado scroll. Flat embroidery only."),
        ("Skirt (Łowicz stripes)", "Woven-stripe lightweight wool/wool-cotton 180–220 gsm (summer: woven-stripe organic cotton 150–170 gsm, labelled substitute), vertical stripes, gathered not tiered, 42 cm at 5T, hem circumference ≈260 cm. Stripe repeat (fixed order, 5T widths): celeste 3.0 / cream 0.8 / crimson 1.2 / deep navy 0.8 / cream 0.8 / celeste 1.5 cm (repeat ≈8.1 cm). Hem: 2 rows cotton-velvet ribbon — crimson 1.5 cm, navy 1.0 cm — 2 cm above the hem."),
        ("Apron", "Warm white #FFFEF7 cotton poplin/linen-cotton 120–150 gsm, bibless waist apron to 5 cm above the skirt hem, rounded bottom corners, cotton lace edge. Two registers: upper — guarda pampa band 5 cm (navy ground stripe, celeste/cream/crimson motif) across the apron at hip level; lower — Polish floral embroidery, central rose 5 cm flanked by two roses 3.5 cm, green leaves, optional fileteado scroll corners. Celeste cotton tape ties, back bow (ties ≤35 cm each at 5T)."),
        ("Petticoat", "Warm white cotton voile, gathered tier + lace hem 2 cm above skirt hem. Draft as gathered rectangle (no pattern piece)."),
        ("Not in this dress", "No separate sash (apron ties + vest lacing do that work). Shoes: black Mary Janes; braid ribbons crimson + celeste. No kerchief (adult/marital signalling, heat)."),
    ],
    fabrics=[
        ("Blouse", "Organic linen/cotton 55/45, warm white/ivory", "130–150 gsm"),
        ("Vest + lining", "Organic cotton velvet or cotton-linen canvas, ink #1A1E2E + cotton voile lining", "220–260 gsm"),
        ("Skirt", "Woven-stripe lightweight wool/wool-cotton (or summer woven-stripe organic cotton substitute)", "180–220 gsm (cotton 150–170)"),
        ("Apron + ties", "Organic cotton poplin / linen-cotton, warm white; celeste cotton tape", "120–150 gsm"),
        ("Petticoat", "Organic cotton voile, warm white", "80–110 gsm"),
    ],
    trims=[
        "Cotton-velvet ribbon: crimson 1.5 cm and navy 1.0 cm, ≈2.9 m each at 5T (hem ≈260 cm + overlap).",
        "Celeste cotton lacing cord ≈1.2 m (loose ends <15 cm per side when tied); celeste cotton tape for apron ties ≈1.6 m if not cut from fabric.",
        "Crimson cotton soutache/braid 0.5 cm ≈2 m (vest edges); cotton lace 1.5–2.5 cm ≈2 m (apron edge, petticoat).",
        "3–4 corozo buttons 15 mm; buttonhole elastic ≈60 cm + skirt button.",
        "Organic cotton floss 1 skein each: crimson, magenta, marigold, leaf green, cream, celeste, navy, terracotta (fileteado).",
        "Extra stripe fabric beyond yardage for stripe matching at seams (yardage is area-based; add ≈10%).",
    ],
    embroidery_note=("Chart divergence to decide: the supplied polish-floral-sprig chart is a poppy/cornflower/wheat sprig "
                     "(37×42 sts, 6.7×7.6 cm at 14ct) from the original brief, while SPEC specifies a layered Polish rose "
                     "(4.5 cm vest / 5 cm apron) with cream filler flowers. Either stitch the sprig as a stated variant, "
                     "recolour cornflowers cream/crimson toward SPEC, or free-embroider roses from the transfer outline. "
                     "Guarda variant chart (crimson/black) tiles in 2×2 blocks to 5.4 cm deep — close to the SPEC 5 cm apron "
                     "band; work at 1×1 blocks (2.7 cm) plus navy rails, or accept 5.4 cm. No fileteado chart is supplied "
                     "for this dress (see three-homelands transfer, print 75% for a 9 cm motif)."),
    construction=[
        "Pre-wash (wool: gentle, check shrinkage), press; verify measurements; toile blouse + vest together so vest ease over blouse is proven before cutting velvet/wool.",
        "Embroider vest fronts/back and apron registers while flat; back all embroidery with voile. Mark lappet positions and eyelet pairs (5) before lining.",
        "Blouse: back opening, shoulders, sleeves, side seams, whitework collar/cuff bands, hem, buttons.",
        "Vest: shoulder and side seams; attach lappets; line fully; bind neckline/armholes/front edges with soutache-edged binding; stitched eyelets; modesty panel behind lacing; lace with celeste cord leaving a 15–25 mm gap, bow at waist, knot cord ends.",
        "Skirt: join stripe panels matching stripe repeat at seams (stripes vertical); hem with 4 cm facing; sew velvet ribbon rows 2 cm above hem; gather to curved waistband with internal elastic; button closure.",
        "Apron: hem sides/bottom with lace, rounded corners; gather top to tie band; topstitch band into ties; check guarda register sits at hip level and roses clear the lace.",
        "Petticoat rectangle + lace. Final fitting: vest must never cinch below body waist +2 cm; arms overhead, sit, steps, toileting (apron unties). Weigh (≤750 g wool at 5T); choose cotton-stripe skirt for hot parades.",
    ],
    illustration_mismatch=("Illustrations show poppy/cornflower embroidery (SPEC: Polish roses), the apron guarda band at the "
        "lower edge reaching nearly to the hem (SPEC: upper register at hip level, apron ending 5 cm above the hem), faint "
        "navy stripes and irregular stripe widths (use the fixed 8.1 cm repeat), and a mostly celeste/white guarda. Sew to "
        "SPEC; pictures are for silhouette only."),
),
"poland-mexico": dict(
    title="Kraków–Jalisco Garden", pair="Poland × Mexico", num="Dress 3",
    story=("A garden worn two ways: Oaxaca flowers on the blouse, Polish flowers on the black vest, and a skirt that "
           "alternates Łowicz woven stripes with Jalisco ribbon tiers — Poland in the weave, Mexico in the ribbons, "
           "garden over all. Deliberately celeste-free as a field colour, to distinguish this pairing."),
    culture=[
        ("Kraków (Bronowice) soft laced vest + Łowicz stripes (Poland, two regions named)",
         "Ink vest with crimson lacing, lappets, soutache, rose embroidery over a floral blouse; woven vertical stripes in the skirt tiers.",
         "Soft vest only — no boning/corsetry/waist reduction; flat embroidery replaces beads/sequins/coral. Łowicz and Kraków are distinct regions combined as stated fusion, not 'the Polish costume'. Stripe tiers here omit celeste (cream/crimson/navy/magenta)."),
        ("Jalisco ribbon tiers (Mexico)",
         "Horizontal cotton grosgrain ribbon rows on poplin tiers, alternating with the stripe tiers; the alternation is the design.",
         "Cotton ribbon sewn flat, no sequins; tier order fixed. Stage folklórico reference named as Jalisco/Jarabe Tapatío, not a generic fiesta costume."),
        ("San Antonino Castillo Velasco floral embroidery (Oaxaca) + china poblana blouse reference (Puebla)",
         "Oaxaca flowers across the blouse yoke and sleeve heads; lace-edged round neckline.",
         "Cotton floss, original arrangement, no copied community blouse; magenta/crimson/marigold/green palette with NO celeste flower in this dress."),
    ],
    sources=[
        "Folk Costume & Embroidery, western Krakow region: https://folkcostume.blogspot.com/2013/05/costume-of-western-krakow-region.html",
        "Łowicz Folk Weaving: https://www.craftheritage.world/technique/owicz-folk-weaving-striped-cloth-poland",
        "Bard Graduate Center, Jalisco: https://bailefolkloricodigitalexhibition.commons.bgc.bard.edu/jalisco/",
        "Lolo Mexican Mercadito, San Antonino: https://lolomercadito.com/blogs/news/san-antonino-town-of-flowers",
        "Oaxaca Auténtico: https://oaxacaautentico.com/en/blog/oaxaca-traditional-clothing-visual-guide/",
    ],
    pieces=[
        ("Blouse", "Ivory #FFF6E5 organic cotton voile/poplin 100–120 gsm, round neckline with cotton lace edge, elbow puff sleeves, back corozo buttons. Oaxaca embroidery: 5 flowers (4 cm) across the yoke in magenta/crimson/marigold/leaf green (no celeste), sleeve-head flowers (3 cm), 1 cm bud scatter; satin petals, chain outline, French-knot centres, voile backing."),
        ("Soft vest (Kraków-inspired)", "Ink #1A1E2E cotton velvet/canvas 220–260 gsm, voile-lined, narrow straps, front lacing in crimson cotton cord, 5 stitched eyelet pairs over modesty panel, waist lappets, crimson soutache. Polish roses 4.5 cm on each front panel + cream filler flowers; back centre rose. Same cut as Dress 2 vest (siblings); lacing colour and blouse distinguish them."),
        ("Skirt Tier 1 (9 cm at 5T) — Łowicz stripe", "Woven-stripe wool/cotton, vertical stripes, celeste-free repeat: cream 2.5 / crimson 1.2 / navy 0.8 / cream 0.8 / magenta 0.6 cm (repeat ≈5.9 cm)."),
        ("Skirt Tier 2 (11 cm) — Jalisco ribbons", "Warm white #FFFEF7 poplin 110–130 gsm; ribbons marigold 2.5 cm + magenta 1.5 cm sewn flat 1 cm above tier hem."),
        ("Skirt Tier 3 (10 cm) — Łowicz stripe", "As Tier 1, gathered onto Tier 2."),
        ("Skirt Tier 4 (12 cm) — Jalisco ribbons", "Ivory #FFF6E5 poplin; ribbons crimson 2.5 cm + marigold 1.5 cm. Total skirt 42 cm at 5T; hem 240–280 cm. Stripe tiers vertical, ribbon tiers horizontal — keep the alternation and order fixed."),
        ("Apron", "Warm white waist apron to 5 cm above hem, lace edge, rounded corners. Embroidery: Polish rose centre (5 cm) with Oaxaca flowers (3.5 cm) either side on a shared green vine — the two floral vocabularies on one cloth. Crimson cotton tape ties, back bow."),
        ("Petticoat / not in this dress", "Warm white voile petticoat (draft rectangle). No sash. Shoes: black Mary Janes; braid ribbons magenta + crimson."),
    ],
    fabrics=[
        ("Blouse", "Organic cotton voile/poplin, ivory #FFF6E5", "100–120 gsm"),
        ("Vest + lining", "Organic cotton velvet/canvas, ink #1A1E2E + voile lining", "220–260 gsm"),
        ("Skirt stripe tiers 1+3", "Woven-stripe lightweight wool/cotton (celeste-free repeat) or cotton substitute", "180–220 gsm (cotton 150–170)"),
        ("Skirt ribbon tiers 2+4", "Organic cotton poplin, warm white / ivory", "110–130 gsm"),
        ("Apron", "Organic cotton poplin/linen-cotton, warm white", "120–150 gsm"),
    ],
    trims=[
        "Cotton grosgrain 2.5 cm: marigold (Tier 2) ≈1.9 m, crimson (Tier 4) ≈2.7 m at 5T (tier circumference +15 cm; verify against your gathered widths).",
        "Cotton grosgrain 1.5 cm: magenta ≈1.9 m, marigold ≈2.7 m at 5T.",
        "Crimson cotton lacing cord ≈1.2 m; crimson cotton tape apron ties ≈1.6 m; crimson soutache 0.5 cm ≈2 m.",
        "Cotton lace 1.5–2.5 cm ≈2.5 m (neckline, cuffs, apron, petticoat). Buttons 15 mm ×3–4; buttonhole elastic ≈60 cm.",
        "Organic cotton floss 1 skein each: magenta, crimson, marigold, leaf green, cream (no celeste needed).",
        "IMPORTANT yardage caveat: pattern yardage assumes a 2-tier skirt (see Caveats); a true SPEC 4-tier skirt needs the stripe and poplin bought separately and likely more total cloth — lay out tier rectangles before buying.",
    ],
    embroidery_note=("Supplied charts: oaxaca-floral-spray (45×37 sts, 8.2×6.7 cm) for the blouse — centre on the yoke and "
                     "add sleeve-head flowers from the transfer outline to reach the SPEC 5-flower arc; polish-floral-sprig "
                     "(poppy/cornflower/wheat, 6.7×7.6 cm) and a small sprig (3.4×4.2 cm) for vest/apron. SPEC grammar is "
                     "Polish roses, not poppy/cornflower — stitch the sprig as a stated variant, recolour toward rose/cream, "
                     "or free-embroider roses. Note the chart's cornflower blue would break this dress's celeste-free rule; "
                     "recolour those petals cream/crimson if following SPEC."),
    construction=[
        "STOP — read the tier discrepancy in Caveats first: the supplied pattern is 2-tier; SPEC is 4-tier. Decide (re-draft 4 tiers from the rectangle method below, or sew 2-tier as a variant) before cutting.",
        "4-tier rectangle method (SPEC): cut each tier as panels totalling waist×1.8 (T1), then ×1.6, ×1.5, ×1.4 approx. gathering (check hem lands 240–280 cm at 5T), tier heights 9/11/10/12 cm + 1 cm seam allowances + 4 cm hem facing on Tier 4. Stripe tiers: stripes vertical, match repeat at panel seams.",
        "Pre-wash, verify measurements, toile blouse + vest. Embroider blouse yoke/sleeves, vest fronts/back, apron while flat; voile-back all embroidery.",
        "Blouse assembly as Dress 1; vest assembly as Dress 2 but crimson lacing/soutache.",
        "Skirt: sew ribbon rows on Tiers 2 and 4 before gathering; join panels per tier; gather T4→T3→T2→T1; waistband with internal elastic + button; hem facing.",
        "Apron + petticoat as Dress 2 (crimson ties). Final fitting: twirl shows stripe/ribbon alternation; vest ease, overhead arms, sitting, toileting. Weigh ≤650 g at 5T (use lighter stripe cloth to balance poplin).",
    ],
    illustration_mismatch=("Illustrations repeat the tiers as ~6 bands including teal ribbon tiers and green stripes "
        "(SPEC: exactly 4 tiers, no teal, no green stripe, no celeste), show poppy/cornflower vest embroidery and blouse "
        "embroidery at neckline/cuffs, braid bows, and the photo-top view is high-angle rather than overhead. Sew to SPEC."),
),
"three-homelands": dict(
    title="Three Homelands Fiesta", pair="Poland × Mexico × Argentina", num="Dress 4",
    story=("All three homelands in one skirt: one tier each for Poland, Mexico and Argentina, under a soft laced vest "
           "and floral apron, tied with a guarda sash. 'Fiesta' means celebration; each tier's origin is named so the "
           "dress reads as a map she can twirl in, not a costume mash-up. The apron is shortened so all three tiers "
           "stay visible."),
    culture=[
        ("Tier 1 — Poland: Łowicz woven stripes + Kraków soft vest",
         "Celeste-inclusive stripe repeat (as Dress 2); deep navy vest (not ink) with celeste lacing, lappets, cream soutache, Polish roses.",
         "Blue-ground Łowicz variant recoloured toward celeste, stated; soft vest, no corsetry/boning; flat embroidery instead of beads/sequins/coral."),
        ("Tier 2 — Mexico: Jalisco ribbon tier + Oaxaca flowers on the blouse",
         "Warm white poplin with three ribbon rows (marigold/magenta/crimson — three rows this dress only); 3 small Oaxaca flowers below the neckline.",
         "Cotton grosgrain sewn flat, no sequins; San Antonino-inspired original flowers in cotton floss."),
        ("Tier 3 — Argentina: celeste pollera tier + guarda pampa hem and sash",
         "Celeste #75AADB gathered pollera tier (Argentine paisana/china full-skirt logic — 'china' here is the Argentine figure, unrelated to china poblana), 6 cm guarda band + cream lace at the hem; guarda sash ties the three tiers together.",
         "Original guarda arrangement recoloured, Mapuche/Ranquel origin credited, woven/embroidered never printed; celeste as colour, never a flag; optional tiny sun accent on the sash end only. Fileteado-inspired scroll on the vest back is painting-inspired embroidery, no lettering."),
    ],
    sources=[
        "Łowicz Folk Weaving: https://www.craftheritage.world/technique/owicz-folk-weaving-striped-cloth-poland",
        "Folk Costume & Embroidery, western Krakow: https://folkcostume.blogspot.com/2013/05/costume-of-western-krakow-region.html",
        "Bard Graduate Center, Jalisco: https://bailefolkloricodigitalexhibition.commons.bgc.bard.edu/jalisco/",
        "Lolo Mexican Mercadito, San Antonino: https://lolomercadito.com/blogs/news/san-antonino-town-of-flowers",
        "CRAFT Heritage, Ranquel Guarda Pampa: https://www.craftheritage.world/technique/ranquel-guarda-pampa-ikat-poncho-weaving-argentina",
        "UNESCO filete porteño: https://ich.unesco.org/en/decisions/10.COM/10.B.4 ; Flag of Argentina colours: https://en.wikipedia.org/wiki/Flag_of_Argentina",
    ],
    pieces=[
        ("Blouse", "Ivory organic linen-cotton 130–150 gsm, round neckline, elbow gathered sleeves, whitework collar/cuff bands (as Dress 2) plus 3 small Oaxaca flowers (3 cm, magenta/marigold/crimson) centred below the neckline. Back corozo buttons."),
        ("Soft vest", "Deep navy #1E3A5F cotton velvet/canvas 220–260 gsm, voile-lined, narrow straps, celeste cord lacing, 5 stitched eyelet pairs, modesty panel, waist lappets, cream soutache. Polish rose 4.5 cm each front panel; back centre rose + fileteado-inspired scroll."),
        ("Skirt Tier 1 — Poland (13 cm at 5T)", "Łowicz woven stripes, Dress 2 repeat incl. celeste: celeste 3.0 / cream 0.8 / crimson 1.2 / navy 0.8 / cream 0.8 / celeste 1.5 cm, vertical, lightweight wool/cotton."),
        ("Skirt Tier 2 — Mexico (14 cm)", "Warm white poplin; three Jalisco ribbon rows: marigold 2.5 cm + magenta 1.5 cm + crimson 1.0 cm, sewn flat."),
        ("Skirt Tier 3 — Argentina (15 cm)", "Celeste #75AADB cotton poplin pollera tier; hem finished with 6 cm guarda pampa band (navy ground, celeste/cream/crimson/terracotta) + cream cotton lace edge below the band. Total skirt 42 cm at 5T."),
        ("Guarda sash", "As Dress 1: 6 cm, navy ground guarda band, worn over vest waist/apron ties, back bow, optional gold sun accent. Keep in all views — it is the Argentine tie holding the tiers together. Pattern sash finishes ≈8 cm wide (see Caveats)."),
        ("Apron (shortened)", "Warm white waist apron to mid-Tier 2 so all three tiers remain visible below it, lace edge. Embroidery: central Polish rose 4.5 cm, Oaxaca flowers 3 cm flanking, guarda diamond motif 3 cm at each bottom corner. Celeste tape ties under the sash. NOTE: supplied apron pattern is full length (skirt −6 cm); shorten it (see Caveats)."),
        ("Petticoat / shoes / hair", "Warm white voile petticoat, lace hem. Navy Mary Janes; three braid ribbons celeste + magenta + crimson, one per homeland."),
    ],
    fabrics=[
        ("Blouse", "Organic linen/cotton 55/45, ivory", "130–150 gsm"),
        ("Vest + lining", "Organic cotton velvet/canvas, deep navy #1E3A5F + voile lining", "220–260 gsm"),
        ("Tier 1 stripe", "Woven-stripe lightweight wool/cotton incl. celeste (or cotton substitute)", "180–220 gsm (cotton 150–170)"),
        ("Tier 2 + apron", "Organic cotton poplin, warm white", "110–150 gsm"),
        ("Tier 3 + sash", "Organic cotton poplin celeste; navy poplin/canvas for sash/guarda ground", "110–180 gsm"),
    ],
    trims=[
        "Cotton grosgrain: marigold 2.5 cm ≈1.7 m, magenta 1.5 cm ≈1.7 m, crimson 1.0 cm ≈1.7 m at 5T (Tier 2 circumference +15 cm).",
        "Cream cotton lace 1.5–2.5 cm ≈3.5 m (Tier 3 hem ≈2.5 m + apron + petticoat); celeste lacing cord ≈1.2 m; celeste apron tape ≈1.6 m.",
        "Cream soutache 0.5 cm ≈2 m; buttons 15 mm ×3–4; buttonhole elastic ≈60 cm; sash fringe ≈15 cm.",
        "Organic cotton floss 1 skein each: crimson, magenta, marigold, celeste, cream, navy, leaf green, terracotta, sun gold.",
        "Buy stripe, warm-white and celeste skirt cloth separately — pattern 'skirt' yardage lumps all tiers (see shopping table note).",
    ],
    embroidery_note=("Supplied charts: combined-floral-spray (45×37 sts, 8.2×6.7 cm; poppy/cornflower/marigold) for the "
                     "apron — SPEC apron is rose + Oaxaca flowers + guarda diamonds at the corners, so use the spray as a "
                     "stated variant or free-embroider to SPEC; guarda-pampa-band (2×2 blocks = 5.4 cm deep, 8.7 cm repeat; "
                     "add navy rails to reach SPEC 6 cm sash/hem); fileteado-scroll-accent transfer (drawn 12 cm wide, "
                     "print at 75% for the SPEC 9 cm motif, mirror for the second side); sun-accent 2.7 cm vs SPEC 2.5 cm."),
    construction=[
        "Pre-wash, verify measurements, toile blouse + vest. Shorten the apron pattern to mid-Tier 2 before cutting (measure on the toile/skirt).",
        "Embroider blouse flowers, vest roses/scroll, apron spray + corner diamonds while flat; voile-back everything.",
        "Blouse (whitework bands + 3 flowers) and vest (celeste lacing, cream soutache) as Dress 2.",
        "Skirt: ribbon rows on Tier 2; guarda band + lace on Tier 3 hem; join panels per tier (match stripes on Tier 1); gather T3→T2→T1; waistband with internal elastic; 4 cm hem facing above the guarda band if growth room is wanted (band itself does not let down — note in fitting).",
        "Apron (shortened) with celeste ties; sash over the top, back bow, optional sun. Petticoat rectangle.",
        "Final fitting: confirm all three tiers show below the apron in a twirl; vest ease, overhead arms, sitting, toileting (sash + apron untie). Weigh ≤650 g at 5T.",
    ],
    illustration_mismatch=("Illustrations show the vest covered in fileteado scroll with tan/cream lacing (SPEC: Polish "
        "roses, celeste lacing, scroll on back only), green in the stripe tier, a full-length apron, sash bow at the front, "
        "braid bows, and brown shoes (SPEC: navy, shortened apron, back bow). Top views are high-angle with face visible. "
        "Sew to SPEC; pictures are for silhouette/tier order only."),
),
}

COMMON_CAVEATS = [
    "FIRST DRAFT — toile first. No dress has been sewn and fitted yet. Make a muslin/toile of blouse + vest (and a gathered skirt sample) before cutting good fabric, especially velvet, wool stripe and celeste poplin.",
    "Verify measurements against the actual child before cutting (DECISIONS D7). SPEC body measures and pattern measures differ slightly (waist 55/57/64 cm SPEC vs 54/57/66 pattern; hip 62/67/82 vs 62/68/82); neck, shoulder, back-waist, armhole, sleeve and bicep in the pattern are stated assumptions. 12T is an extrapolated grade, not a retailer chart row.",
    "SKIRT LENGTH DISCREPANCY: pattern skirt lengths are 42 / 50 / 66 cm (5T/7T/12T); SPEC says 42 / 48 / 62 cm. 5T agrees; at 7T/12T shorten tiers proportionally to SPEC (or confirm the longer length with Damian) — hem should be just below knee (5T/7T) to mid-calf (12T), never floor-length.",
    "Blouse/vest lengths also differ: SPEC blouse 38/42/52 cm and vest 30/34/42 cm (shoulder to hem) vs pattern net piece lengths blouse 28/31/37 cm (hem 3 cm below waist) and vest 27/30/36 cm. The pattern blouse tucks into the waistband; if a longer blouse/vest is wanted, lengthen pieces before cutting and re-check embroidery placement.",
    "Sleeve cap is a simplified gathered dome, not a fitted cap drafted from the armhole; armhole/neck curves are Bézier approximations and the stitch line is only approximately 10 mm inside the cutting line on curves (6–12 mm). Gather the cap between notches and adjust in the toile.",
    "No separate facing, lining, modesty-panel, lappet or petticoat pattern pieces are supplied: bind edges with bias strips, draft the modesty panel/lappets from the vest front, line the vest in voile, and draft the petticoat as a gathered rectangle.",
    "Vest ease: SPEC allows +4 cm chest / +5 cm waist over the blouse with lacing adjusting ±3 cm and never cinching below body waist +2 cm; the pattern drafts the vest front to meet at centre front (leave a 15–25 mm lacing gap) with more ease. Fit the gap + modesty panel in the toile; lacing is decorative/adjustable, not structural.",
    "Yardage is an area-based estimate at 140 cm width (packing efficiency assumed, rounded up), not a nested layout. Add ≈10% for shrinkage, stripe matching and mistakes; multiply by ≈1.27 for 110 cm-wide fabric. Petticoat, vest lining and modesty panel are NOT in the yardage table — buy extra voile (≈0.5–0.8 m).",
    "Embroidery charts are counted cross-stitch (14ct Aida / 28ct linen over 2, 2 strands) with true-size transfer outlines for free embroidery; SPEC stitch grammar is satin/chain/French-knot free embroidery. Either route is acceptable if motif, size, colours and placement follow SPEC; charts are not to scale in print, transfers are true size at 100% (115% at 7T, 135% at 12T).",
    "Polish floral divergence: supplied sprig charts are poppy/cornflower/wheat (original brief); SPEC specifies layered Polish roses with cream fillers. Decide per dress and record the choice; do not present the sprig as the SPEC rose.",
    "Illustrations are AI-generated mockups, not a sewn sample: embroidery/weave are stylised, colours (incl. celeste) must not be sampled from them, and each booklet lists its dress's picture-vs-SPEC mismatches. SPEC wins.",
    "Mesh/3D files (mesh/*.stl/.obj) are stylised solid dress forms for printing, not cloth or patterns; their tier colours also differ from SPEC in places. Do not cut from them.",
    "Open decisions for Damian (DECISIONS.md): guarda recolour/credit and possible weaver commission (D3), stripe recolour (D2), motif density (D5), palette lock (D6), actual measurements + whether 12T is a real target (D7), parade climate/wool weight (D8), booklet language/diacritics (D11). This booklet is in English with diacritics preserved.",
]

DRESS_CAVEATS = {
 "argentina-mexico": ["Pattern tier heights 11.8/13.9/16.4 cm vs SPEC 12/14/16 cm at 5T — close; adjust to SPEC if the ribbon/guarda spacing matters.",
                      "Pattern sash finishes ≈8 cm wide vs SPEC 6 cm; guarda chart band is 5.4 cm deep. Decide finished sash width before embroidering the band."],
 "argentina-poland": ["Apron pattern length is skirt −6 cm (36 cm at 5T) vs SPEC apron to 5 cm above hem (37 cm) — near enough; check guarda register lands at hip level, not at the lower edge as illustrated.",
                      "Stripe matching will need more cloth than the yardage table; buy extra and cut panels with stripes vertical."],
 "poland-mexico": ["⚠ TIER COUNT DISCREPANCY — READ BEFORE CUTTING: the supplied pattern is 2-tier (tier heights 18.9/23.1 cm at 5T), while SPEC requires 4 alternating tiers (9/11/10/12 cm). The pattern was drafted before SPEC existed. Either re-draft 4 tiers by the rectangle method in Construction, or sew the 2-tier version explicitly as a variant — it will not show the stripe/ribbon alternation that defines this dress. Yardage likewise assumes 2 tiers."],
 "three-homelands": ["Pattern tier heights 11.8/13.9/16.4 cm vs SPEC 13/14/15 cm at 5T — adjust so Tier 1 (Poland) reads clearly and the apron ends at mid-Tier 2.",
                      "Apron pattern is full length (skirt −6 cm); SPEC apron is shortened to mid-Tier 2. Shorten before cutting or the tiers will be hidden.",
                      "Pattern sash finishes ≈8 cm wide vs SPEC 6 cm (guarda chart band 5.4 cm deep)."],
}

def yardage(slug):
    rows = {}
    with open(ROOT / "patterns" / "yardage.csv") as f:
        for r in csv.DictReader(f):
            if r["dress"] == slug:
                rows.setdefault(r["size"], {})[r["fabric"]] = float(r["metres_140cm"])
    return rows

def pattern_files(slug):
    return {s: sorted(p.name for p in (ROOT / "patterns" / slug / s).glob("*.svg")) for s in SIZES}

def embroidery_files(slug):
    return sorted(p.name for p in (ROOT / "embroidery" / slug).glob("*.svg"))

MEASURE = [
    ["Size", "Height", "Chest", "Waist (SPEC)", "Hip", "Skirt length (SPEC)", "Blouse length", "Vest length"],
    ["5T", "110 cm", "58 cm", "55 cm", "62 cm", "42 cm", "38 cm", "30 cm"],
    ["7T", "122 cm", "63 cm", "57 cm", "67 cm", "48 cm", "42 cm", "34 cm"],
    ["12T", "~150 cm", "76 cm", "64 cm", "82 cm", "62 cm", "52 cm", "42 cm"],
]
EASE = [
    "Blouse chest ease +8 cm (5T/7T), +10 cm (12T); armhole dropped 1.5 cm for overhead arm raise; side-seam allowance 1.5 cm for growth (pattern allowance is 10 mm — add if letting out is planned).",
    "Soft vest +4 cm chest and +5 cm waist ease over the blouse; lacing adjusts ±3 cm; never cinches below body waist +2 cm. No boning, no stiff interfacing, no waist reduction.",
    "Skirt waistband = body waist +2 cm, curved, ≈3 cm wide at 5T, cotton-lined, internal buttonhole elastic adjusting −4/+2 cm; no tight elastic on skin.",
    "Skirt hem circumference (twirl): 240–280 cm (5T), 280–320 cm (7T), 340–400 cm (12T); tier gather ratio 1:1.8–1:2.2 per tier (pattern ratios are somewhat gentler — check hem circumference in the toile).",
    "Growth: 4 cm deep skirt hem facing (let down once; guarda/ribbon bands do not let down). Motif scale +15% at 7T, +35% at 12T; ribbon/band widths +0.5 cm at 12T only.",
    "Closures: blouse back 3–4 corozo buttons 15 mm (or covered snaps under a placket); vest lacing 5 stitched eyelet pairs, loose cord <15 cm per side, ends knotted; apron/sash ties ≤35 cm each at 5T, back bow.",
]

def sections(slug):
    d = DRESSES[slug]; yd = yardage(slug); pf = pattern_files(slug); ef = embroidery_files(slug)
    S = []  # (kind, payload) blocks shared by MD and PDF renderers
    S.append(("h1", "Contents"))
    toc = ["1. Design story and cultural references", "2. Views (watercolour and photo mockups)",
           "3. Piece by piece", "4. Palette", "5. Shopping list — fabrics and trims",
           "6. Measurements, ease and grading", "7. Pattern index and printing",
           "8. Embroidery — placement, charts, stitches", "9. Construction order",
           "10. Fitting, movement, comfort and safety", "11. Care and storage",
           "12. First-draft caveats and discrepancies — read before cutting", "13. Sources"]
    S.append(("bullets", toc))
    S.append(("callout", "HOW TO USE THIS BOOKLET — designs/SPEC.md is the source of truth. Where patterns, embroidery "
                         "charts or illustrations disagree with SPEC, this booklet says so in §12 and SPEC wins until "
                         "Damian approves a change in DECISIONS.md. Primary size 5T / 110 cm (age 4), graded 7T and 12T. "
                         "Organic fibres only (cotton/linen/wool, incl. cotton lace, grosgrain and floss). Modest, "
                         "movement and twirl first. NO stiff corsetry, boning or waist reduction — soft laced vest only."))
    S.append(("h1", "1. Design story and cultural references"))
    S.append(("p", d["story"]))
    S.append(("p", "Fusion is stated as fusion: this dress combines named regional traditions for a child of those "
                   "heritages; it does not claim to be an authentic regional costume. Regions and techniques are named, "
                   "substitutions for a 4-year-old are stated plainly, and Indigenous origins are credited."))
    S.append(("table", (["Element (region / technique)", "What was borrowed", "Adaptation / substitution for this child"],
                        [[a, b, c] for a, b, c in d["culture"]])))
    S.append(("h1", "2. Views (watercolour and photo mockups)"))
    S.append(("p", "AI-generated design mockups, not a sewn sample. Use them for silhouette, tier order and twirl; take "
                   "colours, motif repeats and construction from SPEC and this booklet. Known picture-vs-SPEC mismatches: "
                   + d["illustration_mismatch"]))
    S.append(("imgs", [(f"illustrations/{slug}/watercolour-back.jpg", "Watercolour — back"),
                       (f"illustrations/{slug}/watercolour-top.jpg", "Watercolour — top (twirl)")]))
    S.append(("imgs", [(f"illustrations/{slug}/photo-front.jpg", "Photo mockup — front"),
                       (f"illustrations/{slug}/photo-side.jpg", "Photo mockup — side"),
                       (f"illustrations/{slug}/photo-top.jpg", "Photo mockup — top (twirl)")]))
    S.append(("h1", "3. Piece by piece"))
    for name, desc in d["pieces"]:
        S.append(("h2", name)); S.append(("p", desc))
    S.append(("h1", "4. Palette"))
    S.append(("p", "Warm ivory (not blue-white) next to the face; saturated warm accents carry at parade distance; celeste "
                   "is the cool counterpoint. Match hexes under daylight; natural-dye variation ± one shade is acceptable "
                   "except celeste #75AADB, matched as closely as dye allows. Avoid neon, pastel-pink fields, orange-red "
                   "near the face and optic-white blouses."))
    S.append(("palette", PALETTE))
    S.append(("h1", "5. Shopping list — fabrics and trims"))
    S.append(("p", "All organic fibres. Yardage below is from patterns/yardage.csv (metres of 140 cm-wide fabric, rounded "
                   "up; area-based estimate — add ≈10% for shrinkage/stripe matching/mistakes, ×1.27 for 110 cm fabric). "
                   "'Skirt' and 'accent' lump several colours/pieces: split the metres by tier/piece colour before buying, "
                   "and add voile for petticoat/lining/modesty panel, which are not in the table."))
    hdr = ["Size", "Blouse", "Vest", "Skirt (all tiers)", "Accent (sash/apron)", "Total"]
    rows = []
    for s in SIZES:
        r = yd[s]; tot = sum(r.values())
        rows.append([s, f"{r.get('blouse',0):.1f} m", f"{r['vest']:.1f} m" if "vest" in r else "—",
                     f"{r.get('skirt',0):.1f} m", f"{r.get('accent',0):.1f} m", f"{tot:.1f} m"])
    S.append(("table", (hdr, rows)))
    S.append(("table", (["Piece", "Fabric (organic)", "Weight"],
                        [[a, b, c] for a, b, c in d["fabrics"]] +
                        [["Lining / backing / petticoat", "Organic cotton voile, warm white/ivory (extra, not in yardage)", "80–110 gsm"],
                         ["Trims (all dresses)", "Cotton grosgrain ribbon (matte), cotton bobbin-look lace 1.5–2.5 cm, cotton soutache 0.5 cm. No polyester satin, sequins, beads or metallic fringe.", "—"]])))
    S.append(("h2", "Trims and notions (5T quantities; scale ribbon lengths with tier circumferences at 7T/12T)"))
    S.append(("bullets", d["trims"] + [
        "Matching organic cotton sewing thread; soft cotton label at side seam (not neck); spare corozo button.",
        "Embroidery: 14ct Aida or 28ct evenweave linen / waste canvas for counted work, or water-soluble stabiliser + crewel needles 7–9 for free embroidery; tapestry needle 24; hoop/frame."]))
    S.append(("h1", "6. Measurements, ease and grading"))
    S.append(("p", "Body measurements (not garment), from retailer charts at the slim end for a slim athletic child "
                   "(references.md §4). Assumption to verify against the wearer before cutting. 12T is extrapolated. "
                   "Skirt length is waist to hem, just below knee (5T/7T) to mid-calf (12T)."))
    S.append(("table", (MEASURE[0], MEASURE[1:])))
    S.append(("bullets", EASE))
    S.append(("h1", "7. Pattern index and printing"))
    S.append(("p", "True-scale SVG pieces in millimetres under patterns/" + slug + "/<size>/. Solid black = cutting line, "
                   "red dashed = stitch line (10 mm seam allowance on sewn edges, none on fold edges), blue = grainline, "
                   "plus notches, piece label (cut quantity, fabric) and a 50×50 mm calibration square. Print at 100% / "
                   "actual size, never 'fit to page'; measure the calibration square first. Tile large pieces with overlap "
                   "and re-measure, or draw rectangle pieces (tiers, waistband, sash, ties) directly on fabric from the net "
                   "dimensions in patterns/VERIFICATION.md + 10 mm allowance. Blouse front and vest back are cut on the "
                   "fold; blouse back and vest front are mirrored pairs; wide tiers are split into panels (label states how "
                   "many to cut). Sizes are independently drafted, not scaled copies."))
    for s in SIZES:
        S.append(("h2", f"patterns/{slug}/{s}/ ({len(pf[s])} pieces)"))
        S.append(("bullets", [f"patterns/{slug}/{s}/{n}" for n in pf[s]]))
    S.append(("h1", "8. Embroidery — placement, charts, stitches"))
    S.append(("p", d["embroidery_note"]))
    S.append(("p", "Shared grammar (5T sizes; +15% at 7T, +35% at 12T): Oaxaca flower 3.5–4.5 cm, 5–6 rounded petals, "
                   "satin petals + chain outline + French-knot/satin centre, pensamientos two-colour shading optional, "
                   "leaf-green lazy-daisy leaves and stem-stitch stems. Polish rose 4–5 cm layered spiral, satin + "
                   "long-and-short stitch, marigold centre dots, 1.5 cm cream filler flowers. Guarda band: central diamond "
                   "3 cm wide, stepped triangles, zigzag rails, 5 cm (apron) / 6 cm (sash/hem). Fileteado scroll 8–10 cm "
                   "S-curve where specified. Sun accent 2.5 cm gold, sash/apron corner only. Matte organic cotton floss, "
                   "3 strands hand / cotton machine thread; DMC codes in embroidery/README.md are colour references — match "
                   "SPEC hexes under daylight. Back all embroidery with soft voile so no knots touch skin."))
    S.append(("imgs", [(f"embroidery/{slug}/placement.svg", "Embroidery placement diagram (schematic, 5T)")]))
    charts = [n for n in ef if n.endswith("-chart.svg")]
    for n in charts:
        S.append(("imgs", [(f"embroidery/{slug}/{n}", f"Chart: embroidery/{slug}/{n} (not to scale; transfer outline is true size at 100%)")]))
    S.append(("bullets", [f"embroidery/{slug}/{n}" for n in ef]))
    S.append(("h1", "9. Construction order"))
    S.append(("numbered", d["construction"] + [
        "Seam finishes throughout: flat-felled or cotton-bound seams; no exposed overlock ridge at neck/waist; French seams or zigzag on voile. Press as you go; press embroidery from the reverse over a towel."]))
    S.append(("h1", "10. Fitting, movement, comfort and safety"))
    S.append(("bullets", [
        "Movement tests before finishing hems: twirl (skirt fans, apron/sash stay put), arms overhead (dropped armhole/gusset, no binding), sit cross-legged, climb steps, bend, toileting unaided as far as age allows (skirt lifts, apron/sash untie, no bodysuit).",
        "Comfort: elbow sleeves with soft band cuffs (no tight elastic); curved cotton-lined waistband; total weight ≤650 g at 5T (Dress 2 wool ≤750 g); nothing restricts breathing — vest lacing decorative, gap over modesty panel.",
        "Modesty/opacity: neckline at collarbone, vest covers torso sides, skirt + petticoat opaque in sunlight (line voile yoke if sheer).",
        "Safety: no sequins/beads/metallic fringe (detachment, scratch); stitched eyelets, no metal against skin; lacing loose ends <15 cm per side, knotted; ties ≤35 cm at 5T; large buttons sewn securely and checked; no heels, dance boots with nails, kerchief or heavy headdress required.",
        "Shoes/hair (suggestion): flat Mary Jane/ballet flat with ankle strap and rubber sole in the dress's shoe colour; optional cotton lace ankle socks; braid(s) with cotton ribbon ties in dress colours.",
        "Fitting order: blouse toile → vest over blouse → skirt waist/hem with petticoat → apron/sash placement → full twirl/photo check against §2 views and SPEC tier/ribbon order."]))
    S.append(("h1", "11. Care and storage"))
    S.append(("bullets", [
        "Wash cool (30 °C), inside out, mild detergent, no bleach; test crimson/magenta for colourfastness first. Wool stripe: gentle wool wash or air and spot-clean; reshape while damp.",
        "Press from the reverse over a towel so embroidery keeps its relief; never iron directly on French knots/satin stitch or cotton velvet pile (steam from reverse).",
        "Store flat or hanging away from prolonged sunlight (reds fade first); keep sash/apron ties loosely bowed, not creased. Check buttons, eyelets and ribbon stitching before each parade."]))
    S.append(("h1", "12. First-draft caveats and discrepancies — read before cutting"))
    S.append(("bullets", DRESS_CAVEATS[slug] + COMMON_CAVEATS))
    S.append(("h1", "13. Sources"))
    S.append(("bullets", d["sources"] + [
        "Project files: designs/SPEC.md (source of truth), references.md (full research + sizing sources), DECISIONS.md (open decisions D1–D11), patterns/README.md + VERIFICATION.md + yardage.csv, embroidery/README.md + VERIFICATION.md, illustrations/PROMPTS-1-2.md / PROMPTS-3-4.md, mesh/README.md."]))
    return S

# ---------- Markdown ----------
def md_escape(t): return t.replace("|", "\\|")
def render_md(slug):
    d = DRESSES[slug]
    L = [f"# {d['title']} — seamstress booklet ({slug})", "",
         f"**{d['num']} · {d['pair']} · Primary size 5T / 110 cm (age 4), graded 7T / 12T · First draft — toile first**", "",
         f"![Watercolour front](../illustrations/{slug}/watercolour-front.jpg)", "",
         "*Cover: watercolour front (AI mockup — sew to SPEC, see §2/§12).*", ""]
    for kind, payload in sections(slug):
        if kind == "h1": L += [f"## {payload}", ""]
        elif kind == "h2": L += [f"### {payload}", ""]
        elif kind == "p": L += [payload, ""]
        elif kind == "callout": L += [f"> **{payload}**", ""]
        elif kind == "bullets": L += [f"- {x}" for x in payload] + [""]
        elif kind == "numbered": L += [f"{i}. {x}" for i, x in enumerate(payload, 1)] + [""]
        elif kind == "imgs":
            for path, cap in payload: L += [f"![{cap}](../{path})", "", f"*{cap}*", ""]
        elif kind == "table":
            hdr, rows = payload
            L += ["| " + " | ".join(map(md_escape, hdr)) + " |",
                  "|" + "---|" * len(hdr)]
            L += ["| " + " | ".join(md_escape(str(c)) for c in r) + " |" for r in rows] + [""]
        elif kind == "palette":
            L += ["| Swatch | Name | Hex | Role |", "|---|---|---|---|"]
            L += [f"| ■ | {n} | `{h}` | {r} |" for n, h, r in payload] + [""]
    return "\n".join(L) + "\n"

# ---------- PDF ----------
def render_pdf(slug, tmpdir):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
                                    Table, TableStyle, PageBreak, KeepTogether, HRFlowable)
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from PIL import Image as PILImage
    import cairosvg, html as htmlmod
    pdfmetrics.registerFont(TTFont("Serif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
    pdfmetrics.registerFont(TTFont("Serif-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"))
    pdfmetrics.registerFont(TTFont("Sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("Sans-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif", boldItalic="Serif-Bold")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold")
    d = DRESSES[slug]
    NAVY = colors.HexColor("#1E3A5F"); CELESTE = colors.HexColor("#75AADB")
    CRIMSON = colors.HexColor("#B01E32"); CREAM = colors.HexColor("#F7E8C9")
    st = {
        "title": ParagraphStyle("t", fontName="Serif-Bold", fontSize=27, leading=32, textColor=NAVY, alignment=TA_CENTER),
        "sub": ParagraphStyle("s", fontName="Sans", fontSize=11.5, leading=16, alignment=TA_CENTER, textColor=colors.HexColor("#444444")),
        "h1": ParagraphStyle("h1", fontName="Sans-Bold", fontSize=15, leading=19, textColor=NAVY, spaceBefore=14, spaceAfter=7, keepWithNext=1),
        "h2": ParagraphStyle("h2", fontName="Sans-Bold", fontSize=11.5, leading=15, textColor=CRIMSON, spaceBefore=10, spaceAfter=4, keepWithNext=1),
        "body": ParagraphStyle("b", fontName="Serif", fontSize=10.3, leading=14.8, spaceAfter=6),
        "bullet": ParagraphStyle("bl", fontName="Serif", fontSize=10.3, leading=14.8, leftIndent=14, bulletIndent=4, spaceAfter=4),
        "cap": ParagraphStyle("c", fontName="Sans", fontSize=8.5, leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#555555"), spaceAfter=8),
        "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.6, leading=11.5),
        "cellh": ParagraphStyle("cellh", fontName="Sans-Bold", fontSize=8.6, leading=11.5, textColor=colors.white),
        "callout": ParagraphStyle("co", fontName="Sans", fontSize=9.8, leading=14.5, textColor=NAVY),
    }
    def P(text, style="body"): return Paragraph(htmlmod.escape(text), st[style])
    def img_flowable(rel, max_w, max_h):
        src = ROOT / rel
        if src.suffix == ".svg":
            png = Path(tmpdir) / (slug + "-" + src.parent.name + "-" + src.stem + ".png")
            cairosvg.svg2png(url=str(src), write_to=str(png), output_width=1400, background_color="white")
            src = png
        with PILImage.open(src) as im: w, h = im.size
        scale = min(max_w / w, max_h / h)
        return RLImage(str(src), width=w * scale, height=h * scale)
    story = [Spacer(1, 10*mm), P(d["title"], "title"), Spacer(1, 3*mm),
             P(f"{d['num']} · {d['pair']} · seamstress booklet", "sub"),
             P("Primary size 5T / 110 cm (age 4), graded 7T / 12T · First draft — toile first", "sub"),
             Spacer(1, 5*mm), HRFlowable(width="55%", thickness=2.2, color=CELESTE, hAlign="CENTER"), Spacer(1, 5*mm)]
    cover = img_flowable(f"illustrations/{slug}/watercolour-front.jpg", 118*mm, 158*mm)
    cover.hAlign = "CENTER"; story += [cover, Spacer(1, 4*mm),
        P("Cover: watercolour front (AI mockup — sew to designs/SPEC.md; mismatches listed in §2 and §12).", "cap"),
        P(f"booklets/{slug}.md · patterns/{slug}/ · embroidery/{slug}/ · illustrations/{slug}/", "cap"), PageBreak()]
    for kind, payload in sections(slug):
        if kind == "h1": story.append(P(payload, "h1"))
        elif kind == "h2": story.append(P(payload, "h2"))
        elif kind == "p": story.append(P(payload))
        elif kind == "callout":
            t = Table([[P(payload, "callout")]], colWidths=[174*mm])
            t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), CREAM), ("BOX", (0,0), (-1,-1), 1, CRIMSON),
                                   ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
                                   ("LEFTPADDING", (0,0), (-1,-1), 10), ("RIGHTPADDING", (0,0), (-1,-1), 10)]))
            story += [t, Spacer(1, 4*mm)]
        elif kind == "bullets":
            for x in payload: story.append(Paragraph(htmlmod.escape(x), st["bullet"], bulletText="•"))
            story.append(Spacer(1, 2*mm))
        elif kind == "numbered":
            for i, x in enumerate(payload, 1):
                story.append(Paragraph(htmlmod.escape(x), st["bullet"], bulletText=f"{i}."))
            story.append(Spacer(1, 2*mm))
        elif kind == "imgs":
            n = len(payload); max_w = (174/n - 4)*mm; max_h = 150*mm if n == 1 else 92*mm
            cells, caps = [], []
            for path, cap in payload:
                im = img_flowable(path, max_w, max_h); im.hAlign = "CENTER"; cells.append(im); caps.append(P(cap, "cap"))
            t = Table([cells, caps], colWidths=[174*mm/n]*n)
            t.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 3),
                                   ("RIGHTPADDING", (0,0), (-1,-1), 3)]))
            story.append(t)
        elif kind in ("table", "palette"):
            if kind == "palette":
                hdr = ["", "Name", "Hex", "Role"]
                rows = [["", n, h, r] for n, h, r in payload]
                widths = [12*mm, 42*mm, 26*mm, 94*mm]
            else:
                hdr, rows = payload
                widths = [174*mm/len(hdr)]*len(hdr)
                if len(hdr) == 3: widths = [38*mm, 98*mm, 38*mm]
                if len(hdr) == 8: widths = [16*mm] + [22.5*mm]*7
            data = [[P(str(c), "cellh") for c in hdr]] + [[P(str(c), "cell") for c in r] for r in rows]
            t = Table(data, colWidths=widths, repeatRows=1)
            style = [("BACKGROUND", (0,0), (-1,0), NAVY), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#BBBBBB")),
                     ("VALIGN", (0,0), (-1,-1), "TOP"), ("TOPPADDING", (0,0), (-1,-1), 4),
                     ("BOTTOMPADDING", (0,0), (-1,-1), 4), ("LEFTPADDING", (0,0), (-1,-1), 5),
                     ("RIGHTPADDING", (0,0), (-1,-1), 5),
                     ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F4F7FB")])]
            if kind == "palette":
                for i, (_, hx, _) in enumerate(payload, 1):
                    style.append(("BACKGROUND", (0,i), (0,i), colors.HexColor(hx)))
            t.setStyle(TableStyle(style)); story += [t, Spacer(1, 3*mm)]
    def footer(canvas, doc):
        canvas.saveState(); canvas.setFont("Sans", 8); canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(18*mm, 12*mm, f"{d['title']} ({slug}) — first draft, SPEC governs")
        canvas.drawRightString(192*mm, 12*mm, f"Page {doc.page}"); canvas.restoreState()
    doc = SimpleDocTemplate(str(OUT / f"{slug}.pdf"), pagesize=A4,
                            leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
                            title=f"{d['title']} — seamstress booklet", author="Multicultural dress project")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)

def main():
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for slug in DRESSES:
            (OUT / f"{slug}.md").write_text(render_md(slug), encoding="utf-8")
            render_pdf(slug, tmp)
            print("built", slug)

if __name__ == "__main__":
    main()
