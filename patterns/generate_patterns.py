#!/usr/bin/env python3
"""
Parametric sewing-pattern generator for Damian's multicultural dress project.

Stdlib only. Produces editable SVG pattern pieces (units: mm) for
4 dresses x 3 sizes, plus yardage.csv.

Conventions
-----------
* Every piece is drafted first as a STITCH line (net dimensions, mm).
* The CUTTING line is the stitch line expanded by the 10 mm seam allowance
  on every sewn edge. Fold edges get no allowance. The expansion is done
  parametrically per piece (each drafting parameter is nudged outward),
  so the dashed stitch line is an honest 10 mm inside the cutting line
  on straight edges and approximately so on curves.
* Blouse front and vest back are half-patterns cut on the fold.
  Blouse back (button opening) and vest front (laced opening) are
  half-patterns cut as a mirrored pair.
* Skirt tiers are rectangles. A tier whose total gathered width exceeds
  a sewable panel is split into equal panels; the SVG shows ONE panel
  and the label states the cut quantity. Panel seams are included in
  the panel width via the seam allowance on both short edges.

Run:  python3 generate_patterns.py
Then: python3 verify_patterns.py
"""
import csv
import math
import os
from xml.sax.saxutils import escape

SA = 10.0  # seam allowance, mm
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- sizes
# Body measurements in cm. Chest/waist/skirt-length are the brief's values;
# the rest are stated assumptions (see README.md "Measurement assumptions").
SIZES = {
    "110cm-5T": dict(height=110, chest=58, waist=54, hip=62, skirt_len=42,
                     neck=27, shoulder_w=26, back_waist=25, armhole=13.5,
                     sleeve_len=16, bicep=20),
    "122cm-7T": dict(height=122, chest=63, waist=57, hip=68, skirt_len=50,
                     neck=29, shoulder_w=28, back_waist=28, armhole=15.0,
                     sleeve_len=18, bicep=22),
    "150cm-12T": dict(height=150, chest=76, waist=66, hip=82, skirt_len=66,
                      neck=32, shoulder_w=33, back_waist=34, armhole=17.5,
                      sleeve_len=22, bicep=26),
}

DRESSES = {
    "argentina-mexico": dict(vest=False, tiers=3, sash=True, apron=False,
                             skirt="3-tier gathered skirt"),
    "argentina-poland": dict(vest=True, tiers=1, sash=False, apron=True,
                             skirt="striped gathered skirt"),
    "poland-mexico": dict(vest=True, tiers=2, sash=False, apron=True,
                          skirt="2-tier gathered skirt"),
    "three-homelands": dict(vest=True, tiers=3, sash=True, apron=True,
                            skirt="3-tier gathered skirt"),
}

FABRICS = {
    "blouse": "organic cotton voile/lawn (blouse fabric)",
    "vest": "organic cotton twill or cotton velveteen (vest fabric)",
    "skirt": "organic cotton poplin/lawn (skirt fabric)",
    "accent": "organic cotton poplin (accent fabric: sash/apron)",
}

# ------------------------------------------------------- path primitives
# A path is a list of segments: ("M",x,y) ("L",x,y) ("C",x1,y1,x2,y2,x,y) ("Z",)
def path_d(segs, dx=0.0, dy=0.0):
    out = []
    for s in segs:
        if s[0] == "Z":
            out.append("Z")
        elif s[0] in ("M", "L"):
            out.append(f"{s[0]}{s[1]+dx:.1f},{s[2]+dy:.1f}")
        elif s[0] == "C":
            out.append("C" + " ".join(
                f"{s[i]+dx:.1f},{s[i+1]+dy:.1f}" for i in (1, 3, 5)))
    return " ".join(out)


def sample(segs, steps=24):
    """Sample a path (M/L/C/Z) into polygon points."""
    pts, cur, start = [], None, None
    for s in segs:
        if s[0] == "M":
            cur = start = (s[1], s[2]); pts.append(cur)
        elif s[0] == "L":
            cur = (s[1], s[2]); pts.append(cur)
        elif s[0] == "C":
            p0, p1, p2, p3 = cur, (s[1], s[2]), (s[3], s[4]), (s[5], s[6])
            for i in range(1, steps + 1):
                t = i / steps; u = 1 - t
                pts.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                            u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
            cur = p3
        elif s[0] == "Z":
            pts.append(start)
    return pts


def bbox(segs):
    pts = sample(segs)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def area(segs):
    pts = sample(segs)
    return abs(sum(pts[i][0]*pts[i+1][1] - pts[i+1][0]*pts[i][1]
                   for i in range(len(pts)-1))) / 2.0


# ------------------------------------------------------------ piece draft
class Piece:
    def __init__(self, name, cut_label, cut_qty, fabric_key, stitch, cutting,
                 fold=False, grain="v", notches=(), marks=(), notes=(),
                 meta=None, efficiency=0.70):
        self.name, self.cut_label, self.cut_qty = name, cut_label, cut_qty
        self.fabric_key, self.stitch, self.cutting = fabric_key, stitch, cutting
        self.fold, self.grain = fold, grain
        self.notches, self.marks, self.notes = list(notches), list(marks), list(notes)
        self.meta = meta or {}
        self.efficiency = efficiency

    @property
    def fabric_area_mm2(self):
        """Cloth consumed: fold pieces mirror, others multiply by cut qty."""
        a = area(self.cutting)
        return a * (2 if self.fold else self.cut_qty)


def blouse(s, front):
    """Half blouse. x: centre (0) -> side. y: shoulder line (0) -> hem.
    Chest ease +8 cm, waist ease +10 cm, hem 3 cm below waist."""
    e = lambda v: v * SA  # expand flag 0/1 -> mm
    def draft(x):
        quarter_chest = (s["chest"] + 8) * 10 / 4
        quarter_hem = (s["waist"] + 10) * 10 / 4 + 10  # slight A-line
        length = (s["back_waist"] + 3) * 10
        neck_half = s["neck"] * 10 / 6
        neck_depth = (60 if front else 20) + (s["height"] - 110) * 0.4
        shoulder_x = s["shoulder_w"] * 10 / 2
        shoulder_y = 25 + (s["height"] - 110) * 0.18
        arm_y = s["armhole"] * 10
        # expanded (cutting) coordinates
        cx0 = 0 if front else -e(x)          # front: fold; back: centre seam
        top = -e(x)                          # neck/shoulder allowance
        side_c = quarter_chest + e(x)
        side_h = quarter_hem + e(x)
        hem = length + e(x)
        return [
            ("M", cx0, neck_depth - (e(x) * 0.7 if front else e(x))),
            # neck curve up to neck/shoulder point
            ("C", cx0 + neck_half * 0.55, neck_depth - e(x) * 0.7,
                  neck_half - 5, top + 8, neck_half + e(x) * 0.4, top + 5),
            # shoulder seam
            ("L", shoulder_x + e(x) * 0.7, shoulder_y - e(x) * 0.7),
            # armhole curve (concave) to side seam at chest level
            ("C", shoulder_x - 12, shoulder_y + (arm_y - shoulder_y) * 0.45,
                  side_c - 18, arm_y - 28, side_c, arm_y),
            # side seam, slight A-line to hem
            ("C", side_c + 2, arm_y + (hem - arm_y) * 0.5,
                  side_h, hem - 30, side_h, hem),
            ("L", cx0, hem),
            ("Z",),
        ], dict(quarter_chest=quarter_chest, length=length, arm_y=arm_y)
    stitch, info = draft(0)
    cutting, _ = draft(1)
    marks = []
    if not front:  # button positions down centre back
        for i in range(4):
            marks.append(("circle", 12, 45 + i * (info["length"] - 80) / 3, 3))
    return Piece(
        "blouse-front" if front else "blouse-back",
        "cut 1 on fold" if front else "cut 2 (mirrored pair)",
        1 if front else 2, "blouse", stitch, cutting, fold=front,
        notches=[(info["quarter_chest"], info["arm_y"])],
        marks=marks,
        notes=[f"chest ease +8cm; hem 3cm below waist",
               "centre front = fold" if front else "centre back button opening"],
        meta=dict(net_width_mm=round(info["quarter_chest"], 1),
                  net_length_mm=round(info["length"], 1)))


def sleeve(s):
    """Short puff sleeve. Width = bicep + 14 cm of gather; cap is a smooth
    dome approximation (see README rough spots). Hem gathered to elastic."""
    def draft(x):
        w = (s["bicep"] + 14) * 10
        length = s["sleeve_len"] * 10
        cap = 70 + (s["height"] - 110) * 0.6
        hem_w = (s["bicep"] + 8) * 10
        inset = (w - hem_w) / 2
        e = x * SA
        return [
            ("M", inset - e, length + e),
            ("L", -e, cap),
            ("C", -e, cap * 0.25, w * 0.22, -e, w / 2, -e),
            ("C", w * 0.78, -e, w + e, cap * 0.25, w + e, cap),
            ("L", w - inset + e, length + e),
            ("Z",),
        ], w, length
    stitch, w, length = draft(0)
    cutting, _, _ = draft(1)
    return Piece("blouse-sleeve", "cut 2", 2, "blouse", stitch, cutting,
                 notches=[(w / 2, 0), (w * 0.25, 18), (w * 0.75, 18)],
                 notes=["puff sleeve; cap gathered into armhole",
                        "hem: elastic channel or gather to cuff"],
                 meta=dict(net_width_mm=round(w, 1), net_length_mm=round(length, 1)))


def vest(s, front):
    """Soft laced vest (no boning). Front: one side of the laced opening,
    cut 2. Back: half pattern on fold. Ease over blouse: chest +10 cm."""
    def draft(x):
        quarter_chest = (s["chest"] + 10) * 10 / 4
        quarter_hem = (s["waist"] + 8) * 10 / 4
        length = (s["back_waist"] + 2) * 10
        neck_half = (60 if front else 55) + (s["height"] - 110) * 0.35
        neck_depth = ((100 if front else 40) + (s["height"] - 110) * 0.7)
        strap = 35 + (s["height"] - 110) * 0.25   # shoulder strap width
        shoulder_x = neck_half + strap
        shoulder_y = 30 + (s["height"] - 110) * 0.2
        arm_y = (s["armhole"] + 2) * 10           # deeper than blouse armhole
        e = x * SA
        cx0 = -e if front else 0                  # front opening edge / fold
        return [
            ("M", cx0, neck_depth - e * 0.7),
            ("C", cx0 + neck_half * 0.6, neck_depth - e * 0.7,
                  neck_half - 5, -e + 10, neck_half + e * 0.4, -e + 6),
            ("L", shoulder_x + e * 0.7, shoulder_y - e * 0.7),
            ("C", shoulder_x - 8, shoulder_y + (arm_y - shoulder_y) * 0.5,
                  quarter_chest + e - 14, arm_y - 24, quarter_chest + e, arm_y),
            ("C", quarter_chest + e + 2, arm_y + (length + e - arm_y) * 0.5,
                  quarter_hem + e, length + e - 24, quarter_hem + e, length + e),
            ("L", cx0, length + e),
            ("Z",),
        ], quarter_chest, length
    stitch, qc, length = draft(0)
    cutting, _, _ = draft(1)
    marks = []
    if front:  # eyelet positions for soft lacing, 14 mm from opening edge
        n = 5
        for i in range(n):
            marks.append(("circle", 14, 55 + i * (length - 95) / (n - 1), 2.5))
    return Piece(
        "vest-front" if front else "vest-back",
        "cut 2 (mirrored pair)" if front else "cut 1 on fold",
        2 if front else 1, "vest", stitch, cutting, fold=not front,
        notches=[(qc, (s["armhole"] + 2) * 10)],
        marks=marks,
        notes=(["soft lacing eyelets marked; no boning",
                "leave 15-25mm lacing gap at centre front"] if front
               else ["centre back = fold", "soft vest, no boning"]),
        meta=dict(net_width_mm=round(qc, 1), net_length_mm=round(length, 1)))


def rectangle(name, cut_label, qty, fabric, net_w, net_h, grain="v",
              notes=(), meta=None, efficiency=0.88, rounded_bottom=0):
    """Rectangle piece; stitch = net, cutting = net + SA all round.
    rounded_bottom>0 rounds the two bottom corners (apron)."""
    r = rounded_bottom
    def draft(x):
        e = x * SA
        w, h = net_w + 2 * e, net_h + 2 * e
        if r:
            rr = r + e
            return [("M", -e, -e), ("L", net_w + e, -e),
                    ("L", net_w + e, net_h + e - rr),
                    ("C", net_w + e, net_h + e - rr * 0.3,
                          net_w + e - rr * 0.3, net_h + e,
                          net_w + e - rr, net_h + e),
                    ("L", -e + rr, net_h + e),
                    ("C", -e + rr * 0.3, net_h + e, -e, net_h + e - rr * 0.3,
                          -e, net_h + e - rr),
                    ("Z",)]
        return [("M", -e, -e), ("L", net_w + e, -e),
                ("L", net_w + e, net_h + e), ("L", -e, net_h + e), ("Z",)]
    return Piece(name, cut_label, qty, fabric, draft(0), draft(1),
                 grain=grain,
                 notches=[(net_w / 2, 0), (net_w / 2, net_h)],
                 notes=list(notes), meta=meta or
                 dict(net_width_mm=round(net_w, 1), net_length_mm=round(net_h, 1)),
                 efficiency=efficiency)


def skirt_pieces(s, tiers):
    """Gathered skirt tiers. Returns list[Piece].
    3-tier: widths waist x1.8, x1.6 of tier1, x1.5 of tier2;
            lengths 28/33/39% of skirt length.
    2-tier: widths waist x1.9, x1.7 of tier1; lengths 45/55%.
    1-tier: width waist x2.6, full length (striped gathered skirt).
    Panels: split so one panel <= 100 cm net width."""
    waist, total_len = s["waist"] * 10, s["skirt_len"] * 10
    if tiers == 3:
        ratios, fracs = [1.8, 1.8 * 1.6, 1.8 * 1.6 * 1.5], [0.28, 0.33, 0.39]
    elif tiers == 2:
        ratios, fracs = [1.9, 1.9 * 1.7], [0.45, 0.55]
    else:
        ratios, fracs = [2.6], [1.0]
    pieces = []
    for i, (ratio, frac) in enumerate(zip(ratios, fracs), 1):
        total_w = waist * ratio
        net_len = total_len * frac
        panels = max(1, math.ceil(total_w / 1000))
        panel_w = total_w / panels
        name = "skirt-panel" if tiers == 1 else f"skirt-tier{i}"
        gather = ratio if i == 1 else ratio / ratios[i - 2]
        pieces.append(rectangle(
            name, f"cut {panels} panel(s)", panels, "skirt",
            panel_w, net_len,
            notes=[f"tier total width {total_w/10:.1f}cm = waist x{ratio:.2f}",
                   f"gather ratio at top edge x{gather:.2f}",
                   f"net length {net_len/10:.1f}cm of {total_len/10:.0f}cm skirt"],
            meta=dict(net_width_mm=round(panel_w, 1),
                      net_length_mm=round(net_len, 1),
                      tier_total_width_mm=round(total_w, 1),
                      panels=panels, gather_ratio=round(gather, 2),
                      tier_index=i, tier_count=tiers)))
    return pieces


def waistband(s):
    """Skirt waistband: waist + 8 cm overlap, cut 8 cm wide (folds to ~3 cm)."""
    return rectangle("skirt-waistband", "cut 1", 1, "skirt",
                     (s["waist"] + 8) * 10, 60, grain="h",
                     notes=["fold lengthwise; button/buttonhole or hook at overlap",
                            "finished width approx 30mm"])


def sash(s):
    """Long sash, cut as 2 halves joined at centre back.
    Total length waist x2.4 (min 140 cm), cut width 18 cm (folds to 8 cm)."""
    total = max(1400, s["waist"] * 10 * 2.4)
    return rectangle("sash", "cut 2 halves, join at centre", 2, "accent",
                     total / 2, 160, grain="h",
                     notes=[f"total sash length {total/10:.0f}cm",
                            "fold lengthwise; finished width approx 80mm",
                            "point or square ends: trim after joining"],
                     meta=dict(net_width_mm=round(total / 2, 1),
                               net_length_mm=160, sash_total_mm=round(total, 1)))


def apron(s):
    """Waist apron panel + tie band. Panel width waist x0.95 (front only,
    lightly gathered), length skirt - 6 cm, rounded bottom corners."""
    panel = rectangle("apron", "cut 1", 1, "accent",
                      s["waist"] * 10 * 0.95, (s["skirt_len"] - 6) * 10,
                      notes=["gather top edge to apron tie band front section",
                             "hem sides/bottom before attaching band"],
                      rounded_bottom=60, efficiency=0.80)
    tie_len = s["waist"] * 10 + 700  # waist + 35 cm tie each side
    tie = rectangle("apron-tie", "cut 1", 1, "accent", tie_len, 60, grain="h",
                    notes=[f"total band+ties {tie_len/10:.0f}cm",
                           "fold lengthwise over apron top edge; ties at back"])
    return [panel, tie]


def dress_pieces(slug, s):
    d = DRESSES[slug]
    pieces = [blouse(s, True), blouse(s, False), sleeve(s)]
    if d["vest"]:
        pieces += [vest(s, True), vest(s, False)]
    pieces += skirt_pieces(s, d["tiers"])
    pieces.append(waistband(s))
    if d["sash"]:
        pieces.append(sash(s))
    if d["apron"]:
        pieces += apron(s)
    return pieces


# ------------------------------------------------------------------- SVG
def render_svg(slug, size_name, s, p):
    cx0, cy0, cx1, cy1 = bbox(p.cutting)
    pw, ph = cx1 - cx0, cy1 - cy0
    margin, header = 15.0, 88.0
    width = max(pw + 2 * margin, 340.0)
    height = header + ph + 2 * margin
    dx, dy = margin - cx0, header + margin - cy0

    sx0, sy0, sx1, sy1 = bbox(p.stitch)
    meta_attrs = " ".join(f'data-{k.replace("_", "-")}="{v}"'
                          for k, v in p.meta.items())
    label = [
        f"{slug} / {p.name} / size {size_name} (height {s['height']}cm)",
        f"{p.cut_label}  |  fabric: {FABRICS[p.fabric_key]}",
        f"seam allowance 10mm included (dashed = stitch line)",
        f"cutting size {pw/10:.1f} x {ph/10:.1f} cm",
    ] + p.notes + ["PRINT AT 100% - do not fit to page. Square must measure 50x50mm."]

    # grainline through piece centre (stitch coords)
    gx, gy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    if p.grain == "v":
        gl = min(ph * 0.55, 260)
        grain = (f'<line x1="{gx+dx:.1f}" y1="{gy+dy-gl/2:.1f}" x2="{gx+dx:.1f}" '
                 f'y2="{gy+dy+gl/2:.1f}" class="grain"/>'
                 f'<path d="M{gx+dx-4:.1f},{gy+dy-gl/2+9:.1f} L{gx+dx:.1f},{gy+dy-gl/2:.1f} '
                 f'L{gx+dx+4:.1f},{gy+dy-gl/2+9:.1f}" class="grain"/>'
                 f'<path d="M{gx+dx-4:.1f},{gy+dy+gl/2-9:.1f} L{gx+dx:.1f},{gy+dy+gl/2:.1f} '
                 f'L{gx+dx+4:.1f},{gy+dy+gl/2-9:.1f}" class="grain"/>')
    else:
        gl = min(pw * 0.55, 320)
        grain = (f'<line x1="{gx+dx-gl/2:.1f}" y1="{gy+dy:.1f}" x2="{gx+dx+gl/2:.1f}" '
                 f'y2="{gy+dy:.1f}" class="grain"/>'
                 f'<path d="M{gx+dx-gl/2+9:.1f},{gy+dy-4:.1f} L{gx+dx-gl/2:.1f},{gy+dy:.1f} '
                 f'L{gx+dx-gl/2+9:.1f},{gy+dy+4:.1f}" class="grain"/>'
                 f'<path d="M{gx+dx+gl/2-9:.1f},{gy+dy-4:.1f} L{gx+dx+gl/2:.1f},{gy+dy:.1f} '
                 f'L{gx+dx+gl/2-9:.1f},{gy+dy+4:.1f}" class="grain"/>')

    notches = "".join(
        f'<path d="M{nx+dx-4:.1f},{ny+dy:.1f} L{nx+dx:.1f},{ny+dy+7:.1f} '
        f'L{nx+dx+4:.1f},{ny+dy:.1f}" class="notch"/>' for nx, ny in p.notches)
    marks = "".join(
        f'<circle cx="{mx+dx:.1f}" cy="{my+dy:.1f}" r="{r}" class="mark"/>'
        for kind, mx, my, r in p.marks if kind == "circle")
    fold = ""
    if p.fold:
        fold = (f'<line x1="{dx:.1f}" y1="{sy0+dy:.1f}" x2="{dx:.1f}" '
                f'y2="{sy1+dy:.1f}" class="fold"/>'
                f'<text x="{dx+4:.1f}" y="{(sy0+sy1)/2+dy:.1f}" class="small" '
                f'transform="rotate(-90 {dx+4:.1f} {(sy0+sy1)/2+dy:.1f})" '
                f'text-anchor="middle">FOLD</text>')
    texts = "".join(
        f'<text x="78" y="{24 + i*11}" class="{"title" if i == 0 else "small"}">'
        f'{escape(t)}</text>' for i, t in enumerate(label))

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- {slug} {p.name} size {size_name}: units are millimetres.
     Print at 100% (actual size); calibration square = 50x50mm.
     Seam allowance 10mm included; dashed line = stitch line. -->
<svg xmlns="http://www.w3.org/2000/svg" width="{width:.1f}mm" height="{height:.1f}mm"
     viewBox="0 0 {width:.1f} {height:.1f}"
     data-dress="{slug}" data-piece="{p.name}" data-size="{size_name}"
     data-cut-qty="{p.cut_qty}" data-fold="{str(p.fold).lower()}"
     data-fabric="{p.fabric_key}" data-seam-allowance-mm="{SA:.0f}"
     data-cutting-width-mm="{pw:.1f}" data-cutting-height-mm="{ph:.1f}" {meta_attrs}>
  <style>
    .cutting {{ fill: none; stroke: #000; stroke-width: 0.7; }}
    .stitch {{ fill: none; stroke: #c00; stroke-width: 0.4; stroke-dasharray: 4 3; }}
    .grain {{ fill: none; stroke: #06c; stroke-width: 0.5; }}
    .notch {{ fill: none; stroke: #000; stroke-width: 0.5; }}
    .mark {{ fill: none; stroke: #c00; stroke-width: 0.5; }}
    .fold {{ stroke: #090; stroke-width: 0.5; stroke-dasharray: 8 3 2 3; }}
    .cal {{ fill: none; stroke: #000; stroke-width: 0.5; }}
    .title {{ font: bold 9px sans-serif; }}
    .small {{ font: 7.5px sans-serif; }}
  </style>
  <rect class="calibration" x="15" y="15" width="50" height="50" fill="none" stroke="#000" stroke-width="0.5"/>
  <text x="15" y="74" class="small">50x50mm</text>
  {texts}
  <path class="cutting" d="{path_d(p.cutting, dx, dy)}"/>
  <path class="stitch" d="{path_d(p.stitch, dx, dy)}"/>
  {fold}{grain}{notches}{marks}
</svg>
'''


def main():
    yardage_rows = []
    total_files = 0
    for slug in DRESSES:
        for size_name, s in SIZES.items():
            pieces = dress_pieces(slug, s)
            outdir = os.path.join(HERE, slug, size_name)
            os.makedirs(outdir, exist_ok=True)
            by_fabric = {}
            for p in pieces:
                with open(os.path.join(outdir, p.name + ".svg"), "w") as f:
                    f.write(render_svg(slug, size_name, s, p))
                total_files += 1
                # metres of 140cm-wide fabric: area / (width x packing eff.)
                metres = p.fabric_area_mm2 / (1400.0 * p.efficiency) / 1000.0
                by_fabric[p.fabric_key] = by_fabric.get(p.fabric_key, 0) + metres
            for fabric, metres in sorted(by_fabric.items()):
                yardage_rows.append(dict(
                    dress=slug, size=size_name, fabric=fabric,
                    metres_140cm=round(math.ceil(metres * 10) / 10, 1),
                    metres_raw=round(metres, 3)))
    with open(os.path.join(HERE, "yardage.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["dress", "size", "fabric",
                                          "metres_140cm", "metres_raw"])
        w.writeheader(); w.writerows(yardage_rows)
    print(f"wrote {total_files} SVG pieces + yardage.csv under {HERE}")
    for r in yardage_rows:
        print(r)


if __name__ == "__main__":
    main()
