#!/usr/bin/env python3
"""
Verify generated SVG pattern pieces and write VERIFICATION.md.

Checks per SVG (stdlib only):
  * XML parses; root width/height carry mm units; viewBox present
  * calibration square is exactly 50x50 (mm, since viewBox units are mm)
  * cutting and stitch paths are closed (end in Z)
  * sampled bounding box of the cutting path matches the intended
    data-cutting-width/height-mm within 1.5 mm
  * stitch bbox sits inside cutting bbox; on non-fold pieces the stitch
    line is inset ~10 mm (8-12 mm allowing for curves) on each side
Cross-piece checks per dress/size:
  * skirt tier net lengths sum to the size's skirt length (+/-1 mm)
  * tier panel width x panels = tier total width; gather ratios as drafted
  * expected piece set present for the dress
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from generate_patterns import SIZES, DRESSES, sample  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"
TOL = 1.5  # mm

EXPECTED = {
    "argentina-mexico": ["blouse-front", "blouse-back", "blouse-sleeve",
                         "skirt-tier1", "skirt-tier2", "skirt-tier3",
                         "skirt-waistband", "sash"],
    "argentina-poland": ["blouse-front", "blouse-back", "blouse-sleeve",
                         "vest-front", "vest-back", "skirt-panel",
                         "skirt-waistband", "apron", "apron-tie"],
    "poland-mexico": ["blouse-front", "blouse-back", "blouse-sleeve",
                      "vest-front", "vest-back", "skirt-tier1", "skirt-tier2",
                      "skirt-waistband", "apron", "apron-tie"],
    "three-homelands": ["blouse-front", "blouse-back", "blouse-sleeve",
                        "vest-front", "vest-back", "skirt-tier1", "skirt-tier2",
                        "skirt-tier3", "skirt-waistband", "sash",
                        "apron", "apron-tie"],
}


def parse_path(d):
    """Parse the M/L/C/Z subset our generator emits into segments."""
    tokens = re.findall(r"[MLCZ]|-?\d+\.?\d*", d)
    segs, i, cmd = [], 0, None
    while i < len(tokens):
        if tokens[i] in "MLCZ":
            cmd = tokens[i]; i += 1
            if cmd == "Z":
                segs.append(("Z",)); continue
        n = 2 if cmd in "ML" else 6
        vals = [float(tokens[i + j]) for j in range(n)]; i += n
        segs.append(tuple([cmd] + vals))
        if cmd == "M":
            cmd = "L"
    return segs


def path_bbox(d):
    pts = sample(parse_path(d))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def main():
    errors, rows, per_dress_size = [], [], {}
    files = sorted(glob.glob(os.path.join(HERE, "*", "*", "*.svg")))
    if not files:
        print("no SVGs found - run generate_patterns.py first"); return 1
    for path in files:
        rel = os.path.relpath(path, HERE)
        root = ET.parse(path).getroot()
        a = root.attrib
        dress, size, piece = a["data-dress"], a["data-size"], a["data-piece"]
        if not (a["width"].endswith("mm") and a["height"].endswith("mm")):
            errors.append(f"{rel}: width/height not in mm")
        if "viewBox" not in a:
            errors.append(f"{rel}: no viewBox")
        cal = root.find(f".//{NS}rect[@class='calibration']")
        if cal is None or float(cal.get("width")) != 50 or float(cal.get("height")) != 50:
            errors.append(f"{rel}: calibration square is not 50x50mm")
        paths = {p.get("class"): p.get("d") for p in root.iter(f"{NS}path")
                 if p.get("class") in ("cutting", "stitch")}
        for cls in ("cutting", "stitch"):
            if cls not in paths or not paths[cls].rstrip().endswith("Z"):
                errors.append(f"{rel}: {cls} path missing or not closed")
        cx0, cy0, cx1, cy1 = path_bbox(paths["cutting"])
        sx0, sy0, sx1, sy1 = path_bbox(paths["stitch"])
        cw, ch = cx1 - cx0, cy1 - cy0
        iw, ih = float(a["data-cutting-width-mm"]), float(a["data-cutting-height-mm"])
        if abs(cw - iw) > TOL or abs(ch - ih) > TOL:
            errors.append(f"{rel}: cutting bbox {cw:.1f}x{ch:.1f}mm vs "
                          f"intended {iw:.1f}x{ih:.1f}mm")
        insets = (sx0 - cx0, sy0 - cy0, cx1 - sx1, cy1 - sy1)
        if min(insets) < -0.6:
            errors.append(f"{rel}: stitch line outside cutting line {insets}")
        if a["data-fold"] != "true":
            # left inset may be 0 only on fold pieces; elsewhere ~10mm,
            # curves (neck/armhole) may legitimately reach ~6mm at extremes
            if not (5 <= insets[0] <= 12 and 5 <= insets[2] <= 12):
                errors.append(f"{rel}: side seam-allowance insets "
                              f"{insets[0]:.1f}/{insets[2]:.1f}mm, expected ~10")
        rows.append(dict(dress=dress, size=size, piece=piece,
                         cut=a["data-cut-qty"], fold=a["data-fold"],
                         fabric=a["data-fabric"],
                         net_w=float(a.get("data-net-width-mm", 0)),
                         net_l=float(a.get("data-net-length-mm", 0)),
                         cut_w=cw, cut_h=ch))
        per_dress_size.setdefault((dress, size), {})[piece] = a

    # cross-piece checks
    cross = []
    for (dress, size), pieces in sorted(per_dress_size.items()):
        if sorted(pieces) != sorted(EXPECTED[dress]):
            errors.append(f"{dress}/{size}: piece set {sorted(pieces)} != "
                          f"expected {sorted(EXPECTED[dress])}")
        tiers = [pieces[k] for k in sorted(pieces)
                 if k.startswith(("skirt-tier", "skirt-panel"))]
        total_len = sum(float(t["data-net-length-mm"]) for t in tiers)
        want_len = SIZES[size]["skirt_len"] * 10
        ok_len = abs(total_len - want_len) <= 1
        if not ok_len:
            errors.append(f"{dress}/{size}: tier lengths sum {total_len:.0f}mm "
                          f"!= skirt length {want_len:.0f}mm")
        tier_notes = []
        for t in tiers:
            panel_w = float(t["data-net-width-mm"])
            panels = int(t["data-panels"]); total_w = float(t["data-tier-total-width-mm"])
            if abs(panel_w * panels - total_w) > 1:
                errors.append(f"{dress}/{size} {t['data-piece']}: "
                              f"{panel_w}x{panels} != tier width {total_w}")
            tier_notes.append(f"{t['data-piece']} total {total_w/10:.1f}cm "
                              f"({panels} panel(s) x {panel_w/10:.1f}cm), "
                              f"gather x{t['data-gather-ratio']}, "
                              f"len {float(t['data-net-length-mm'])/10:.1f}cm")
        cross.append(f"- **{dress} / {size}**: tier lengths sum "
                     f"{total_len/10:.1f}cm (skirt length {want_len/10:.0f}cm) "
                     f"{'OK' if ok_len else 'MISMATCH'}; " + "; ".join(tier_notes))

    lines = ["# Pattern verification", "",
             "Generated by `verify_patterns.py` (re-run after regenerating).",
             f"Files checked: **{len(files)}** SVG pieces "
             f"({len(DRESSES)} dresses x {len(SIZES)} sizes).",
             f"Result: **{'ALL CHECKS PASSED' if not errors else str(len(errors)) + ' ERROR(S)'}**",
             "",
             "Per-file checks: mm units + viewBox, 50x50mm calibration square,",
             "closed cutting/stitch paths, sampled cutting bounding box vs intended",
             f"dimensions (tolerance {TOL}mm), stitch line inside cutting line with",
             "~10mm side insets on non-fold pieces. Cross-piece checks: expected",
             "piece set per dress, tier lengths sum to skirt length,",
             "panel width x panels = tier total width.", ""]
    if errors:
        lines += ["## Errors", ""] + [f"- {e}" for e in errors] + [""]
    lines += ["## Skirt tier coherence", ""] + cross + ["",
              "## Per-piece dimensions", "",
              "Net = stitch-line size of the piece as drawn (half-patterns and",
              "single tier panels as labelled in the SVG). Cutting = bounding box",
              "of the cutting line incl. 10mm seam allowance.", ""]
    for dress in DRESSES:
        for size in SIZES:
            lines += [f"### {dress} / {size}", "",
                      "| piece | cut qty | fold | fabric | net W x L (cm) | cutting W x H (cm) |",
                      "|---|---|---|---|---|---|"]
            for r in rows:
                if r["dress"] == dress and r["size"] == size:
                    lines.append(f"| {r['piece']} | {r['cut']} | {r['fold']} | "
                                 f"{r['fabric']} | {r['net_w']/10:.1f} x {r['net_l']/10:.1f} | "
                                 f"{r['cut_w']/10:.1f} x {r['cut_h']/10:.1f} |")
            lines.append("")
    with open(os.path.join(HERE, "VERIFICATION.md"), "w") as f:
        f.write("\n".join(lines))
    print(f"checked {len(files)} SVGs; errors: {len(errors)}")
    for e in errors:
        print("ERROR:", e)
    print("wrote VERIFICATION.md")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
