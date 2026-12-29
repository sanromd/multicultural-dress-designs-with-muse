# Illustration prompts and inspection — Dresses 1–2

Workstream: Dress 1 argentina-mexico "Pampa–Jalisco Twirl" and Dress 2 argentina-poland "Łowicz Pampa".

## Method

- Image generation was available (`media.image_gen`) and was used; no SVG fallback was needed.
- Four generation calls were made, each a three-panel triptych at 1536×1024 on plain white, so that front/back/top (watercolour) and front/side/top (photorealistic) share the same girl, scale and style within each plate. The photorealistic plates used the corresponding watercolour triptych as the dress-design reference image (first/only input image).
- Each triptych was then separated into individual view files by connected-component segmentation on the white background (no neighbour slivers), placed on a 720×1024 white canvas at the original scale; top-down views were centred vertically. Individual files: `watercolour-front.jpg`, `watercolour-back.jpg`, `watercolour-top.jpg`, `photo-front.jpg`, `photo-side.jpg`, `photo-top.jpg` in each dress folder (12 individual images total). The full plates are also kept as `watercolour-triptych.jpg` and `photo-triptych.jpg`, alongside the generator's original `.webp`/`.json` outputs.
- Every generated plate and every cropped individual image was inspected visually against the spec. No image showed an obvious mismatch of the regenerate-worthy kind (wrong colours, missing sash/apron/vest, extra limbs, immodest cut), so no regeneration was performed; the smaller mismatches that remain are listed honestly below rather than risking a worse re-roll.

## Dress 1 — argentina-mexico "Pampa–Jalisco Twirl"

### Prompt 1: watercolour triptych (front / back / top)

> Watercolour and gouache fashion illustration triptych on a plain pure white background, three equal vertical panels side by side with generous white space between them, NO text, NO labels, NO borders. Same 4-5 year old girl in all three panels at exactly the same scale and same illustration style: olive skin, brown eyes, long brown hair, slim athletic build, modest full dress, full body head to shoes visible in front and back panels. This is a costume design plate for parades and cultural afternoons, designed for movement and twirling.
>
> THE DRESS, identical in every panel - "Pampa-Jalisco Twirl", Argentina-Mexico: ivory cotton blouse with short puff sleeves and a square yoke; on the yoke, china poblana / Oaxaca floral hand embroidery shown stitch-by-stitch, individual satin stitches visible: large magenta and marigold-orange flowers with green leaves and stems. Very full long 3-tier gathered skirt reaching below the knees to mid-calf, modest: top tier celeste sky blue (#75AADB), middle tier ivory, bottom tier deep teal. At each tier join, Jalisco ribbon trims: narrow satin ribbons in marigold, magenta and celeste. A wide guarda pampa geometric woven sash tied at the waist: stepped diamond pattern in celeste, white and navy blue, woven wool texture, sash ends hanging at the side. A matching guarda pampa geometric band (stepped diamonds celeste/white/navy) around the hem. Brown leather flat shoes with straps. Visible linen and cotton weave texture, visible wool weave in the sash, hand-painted watercolour edges, detailed stitch-by-stitch embroidery.
>
> LEFT PANEL: front view, standing, arms slightly out, skirt hanging full and bell-shaped, embroidered yoke, sash front and all three skirt tiers clearly visible.
> MIDDLE PANEL: back view of the same girl and same dress, back of ivory blouse with small floral embroidery sprig, sash bow at back waist, same three tiers celeste/ivory/deep teal with marigold/magenta/celeste ribbons, guarda pampa hem band, brown shoes, long brown hair down her back.
> RIGHT PANEL: top-down view looking directly down from above while she twirls mid-spin: head and shoulders at the centre, arms out, the full skirt fanned out into a complete flat circle around her like a flower, concentric rings clearly showing celeste inner tier, ivory middle tier, deep teal outer tier, Jalisco ribbons between tiers, and the guarda pampa stepped-diamond band as the outermost ring; embroidered yoke partly visible at centre.
>
> Anatomically correct, two arms, two legs, five fingers per hand, modest neckline and length, cheerful parade costume, plain white background only.

### Prompt 2: photorealistic triptych (front / side / top), watercolour plate as reference image

> Photorealistic studio mockup triptych on a plain pure white seamless background, three equal vertical panels side by side with generous white space between them, NO text, NO labels, NO borders. Use the first image as the exact dress design reference: reproduce that same dress faithfully as a real sewn garment worn by a generic 4-5 year old child model, olive skin, brown eyes, long brown hair, slim athletic build, modest full dress, same girl and same scale in all three panels, full body head to shoes in front and side panels, soft even studio lighting, sharp fabric detail.
>
> THE REAL DRESS, identical in every panel: ivory cotton blouse with short puff sleeves and square yoke with china poblana / Oaxaca floral hand embroidery, stitch-by-stitch satin stitches visible, large magenta and marigold-orange flowers with green leaves. Very full long 3-tier gathered skirt to mid-calf: top tier celeste sky blue (#75AADB), middle tier ivory, bottom tier deep teal; Jalisco satin ribbon trims in marigold, magenta and celeste at each tier join; wide guarda pampa geometric woven wool sash at the waist, stepped diamonds in celeste, white and navy, ends hanging at the side; matching guarda pampa stepped-diamond band around the hem. Brown leather flat strap shoes. Real visible cotton weave, wool sash weave, real embroidery thread texture, natural fabric folds and movement for twirling at parades and cultural afternoons.
>
> LEFT PANEL: front view standing, arms slightly out, embroidered yoke, sash and all three tiers clearly visible.
> MIDDLE PANEL: true side profile view standing and beginning to turn, skirt bell shape in profile, sash ends visible, tiers and ribbons visible from the side, brown shoes.
> RIGHT PANEL: top-down photograph looking directly down from above mid-twirl: head and shoulders at centre looking up, arms out, full skirt fanned into a complete flat circle around her, concentric rings celeste inner, ivory middle, deep teal outer, marigold/magenta/celeste ribbons between tiers, guarda pampa stepped-diamond outermost ring.
>
> Anatomically correct, two arms, two legs, five fingers per hand, modest neckline and length, joyful expression, plain white background only, photorealistic not illustration.

### Inspection notes — Dress 1

- `watercolour-front.jpg`: Pass. Ivory puff-sleeve blouse, square yoke with magenta/marigold flowers and green leaves, guarda pampa sash with hanging ends, celeste/ivory/deep-teal tiers in the right order, ribbon trims at both joins, guarda pampa hem band, brown strap shoes, modest mid-calf length.
- `watercolour-back.jpg`: Pass. Back yoke sprig, sash bow with long ends, same tier order/ribbons/hem band, brown shoes.
- `watercolour-top.jpg`: Pass. Skirt fans to a near-complete circle; concentric celeste → ivory → deep teal rings with ribbon lines and guarda pampa outer ring; embroidered yoke visible at centre.
- `photo-front.jpg` / `photo-side.jpg` / `photo-top.jpg`: Pass. Same garment read as a real sewn dress; side view is a true profile showing tier bell shape and sash ends; top view matches the watercolour ring order.
- Remaining mismatches (minor): the celeste tier renders slightly deeper/more saturated than #75AADB in shadowed folds; the Jalisco ribbons read mainly magenta + marigold, with the celeste ribbon very thin; the guarda pampa stepped-diamond motif changes scale between sash, hem and top view and is not a true weaving repeat chart; embroidery is stylised — satin-stitch direction is suggested, not countable stitch-by-stitch; the top-down skirt is very slightly oval with a wavy hem and one shoe tip peeking out; the photorealistic plates closely mirror the watercolour composition and retain a slightly illustrative smoothness in skin/fabric, so they are mockups, not evidence of a sewn sample.

## Dress 2 — argentina-poland "Łowicz Pampa"

### Prompt 3: watercolour triptych (front / back / top)

> Watercolour and gouache fashion illustration triptych on a plain pure white background, three equal vertical panels side by side with generous white space between them, NO text, NO labels, NO borders. Same 4-5 year old girl in all three panels at exactly the same scale and same illustration style: olive skin, brown eyes, long brown hair, slim athletic build, modest full dress, full body head to shoes visible in front and back panels. Costume design plate for parades and cultural afternoons, designed for movement and twirling.
>
> THE DRESS, identical in every panel - "Lowicz Pampa", Argentina-Poland: white linen blouse with short puff sleeves and modest round neckline, visible linen weave; over it a soft black laced vest (Polish gorset style, soft fabric not corset-tight) with celeste sky-blue criss-cross lacing down the front centre and small floral embroidery on the vest front edges, tiny red poppies and blue cornflowers shown stitch-by-stitch with individual stitches visible. Very full long Lowicz striped wool skirt to mid-calf, modest, vertical stripes in celeste sky blue, cream, crimson red and navy blue, visible wool weave. Over the front of the skirt a white linen apron reaching nearly to the hem, with a wide guarda pampa geometric woven band across the apron lower edge: stepped diamond pattern in celeste, white and navy; above that band on the apron, an embroidered Polish poppy and cornflower sprig, red poppies and blue cornflowers with green stems, stitch-by-stitch embroidery. Black flat shoes with straps. Hand-painted watercolour edges, visible linen, cotton and wool weave textures.
>
> LEFT PANEL: front view, standing, arms slightly out, white puff sleeves, black vest with celeste lacing clearly visible, white apron with guarda pampa band and poppy/cornflower sprig over the striped skirt, striped skirt visible at both sides of the apron, black shoes.
> MIDDLE PANEL: back view of the same girl and same dress: back of white linen blouse and black vest, apron ties in a bow at the back waist, full Lowicz vertical-striped skirt in celeste/cream/crimson/navy with NO apron covering the back, black shoes, long brown hair down her back.
> RIGHT PANEL: top-down view looking directly down from above while she twirls mid-spin: head and shoulders at the centre, arms out, full striped skirt fanned out into a complete flat circle around her like a flower, vertical stripes radiating outward in celeste, cream, crimson and navy, the white apron fanned as one white sector of the circle with its guarda pampa stepped-diamond band and poppy/cornflower embroidery visible, black vest with celeste lacing partly visible at centre.
>
> Anatomically correct, two arms, two legs, five fingers per hand, modest neckline and length, cheerful parade costume, plain white background only.

### Prompt 4: photorealistic triptych (front / side / top), watercolour plate as reference image

> Photorealistic studio mockup triptych on a plain pure white seamless background, three equal vertical panels side by side with generous white space between them, NO text, NO labels, NO borders. Use the first image as the exact dress design reference: reproduce that same dress faithfully as a real sewn garment worn by a generic 4-5 year old child model, olive skin, brown eyes, long brown hair, slim athletic build, modest full dress, same girl and same scale in all three panels, full body head to shoes in front and side panels, soft even studio lighting, sharp fabric detail.
>
> THE REAL DRESS, identical in every panel: white linen blouse with short puff sleeves and modest round neckline, visible linen weave; soft black laced vest over it, soft fabric not corset-tight, celeste sky-blue criss-cross lacing down the front centre, small floral embroidery on the vest front edges, tiny red poppies and blue cornflowers, stitch-by-stitch embroidery thread texture visible. Very full long Lowicz striped wool skirt to mid-calf, vertical stripes in celeste sky blue, cream, crimson red and navy blue, visible wool weave. White linen apron over the front of the skirt reaching nearly to the hem, wide guarda pampa geometric woven band across the apron lower edge, stepped diamonds in celeste, white and navy, and above it an embroidered Polish poppy and cornflower sprig, red poppies and blue cornflowers with green stems. Black flat strap shoes. Real fabric folds and movement for twirling at parades and cultural afternoons.
>
> LEFT PANEL: front view standing, arms slightly out, puff sleeves, black vest with celeste lacing, white apron with guarda pampa band and poppy/cornflower sprig, striped skirt at both sides, black shoes.
> MIDDLE PANEL: true side profile view standing and beginning to turn, apron edge and striped skirt bell shape in profile, black vest side, puff sleeve, black shoes.
> RIGHT PANEL: top-down photograph looking directly down from above mid-twirl: head and shoulders at centre looking up, arms out, full striped skirt fanned into a complete flat circle around her, stripes radiating outward in celeste, cream, crimson and navy, white apron as one white sector with guarda pampa stepped-diamond band and poppy/cornflower embroidery, black vest with celeste lacing partly visible at centre.
>
> Anatomically correct, two arms, two legs, five fingers per hand, modest neckline and length, joyful expression, plain white background only, photorealistic not illustration.

### Inspection notes — Dress 2

- `watercolour-front.jpg`: Pass. White puff-sleeve linen blouse, soft black vest with celeste criss-cross lacing and small poppy/cornflower embroidery, white apron with guarda pampa band and poppy/cornflower sprig, striped skirt visible at both sides, black strap shoes.
- `watercolour-back.jpg`: Pass. Black vest back, apron-tie bow, full striped skirt uncovered at the back, black shoes.
- `watercolour-top.jpg`: Pass. Striped skirt fans to a full circle with radiating stripes; apron reads as a white sector with guarda pampa band and floral sprig; vest/lacing visible at centre.
- `photo-front.jpg` / `photo-side.jpg` / `photo-top.jpg`: Pass. Same garment as a real sewn dress; side profile shows apron edge over the striped bell skirt; top view matches the watercolour layout.
- Remaining mismatches (minor): in the watercolour plate the navy stripe is faint — thin dark lines, with celeste/crimson/cream dominating (navy reads clearer in the photo side view); the apron guarda pampa band is mostly celeste/white with little navy; Łowicz stripe widths are irregular and not an exact woven repeat; vest and apron embroidery is stylised, stitches suggested rather than countable; in the top views the apron lies over the fanned skirt as a flat sector rather than flaring fully with it; the photorealistic plates mirror the watercolour composition and are slightly illustrative in skin/fabric finish — mockups, not a sewn sample.

## General AI-image limits noted

Embroidery and woven patterns in all 12 images are plausible renderings, not stitch-accurate charts: thread counts, motif repeats and exact colour values (e.g. celeste #75AADB) should be taken from the written spec / swatches, not sampled from these images. Hands, limbs, modesty, shoe colours and piece inventory (sash, vest, apron, tiers) were checked in every view and are correct.
