#!/usr/bin/env python3
"""
Parametric generator: stylised solid dress forms for 3D printing.

These are NOT cloth simulations and NOT wearable-garment patterns. Each dress
is a closed, watertight solid of revolution / lofted profile (flat-capped
top and bottom) suggesting the silhouette of a multicultural dress design:
fitted bodice or vest, waist, flared / tiered / gathered skirt.

Scale
-----
1:4 doll scale. A 110 cm wearer -> 27.5 cm total figure height; the dress
itself is ~22 cm, so every mesh is 220 mm tall. STL/OBJ units are
millimetres (STL is unitless by convention; slicers default to mm).

Construction (manifold by construction)
---------------------------------------
* One indexed loft: rings of N_THETA vertices at increasing z, quads split
  into triangles, plus a centre-vertex fan capping the bottom (z=0, flat,
  so the print stands) and the top (neckline, z=220). Every edge is shared
  by exactly two triangles; the script verifies this, plus signed volume,
  Euler characteristic, degenerate triangles, and (if trimesh is installed)
  trimesh's is_watertight / is_winding_consistent on the written files.
* Tier steps are near-vertical ledges in the profile (radius drops over a
  2 mm rise), not separate intersecting shells.
* Ruffle/gather undulation is an angular sine modulation of the radius,
  strongest at tier hems. It deforms the single surface, so it cannot
  break manifoldness.
* Apron, vest and sash are relief on the same single surface (a smooth
  radial bump over a front panel / bodice / waist band) plus vertex
  colour, NOT separate merged/intersecting geometry. A boolean union of
  a separate apron shell or sash torus would risk non-manifold seams;
  relief keeps one clean printable solid. This is a deliberate trade-off,
  noted in README.md.

Colours
-------
OBJ files carry per-vertex colours (`v x y z r g b`, 0..1) approximating
the design palettes. Binary STL carries no colour; paint, or use a
multi-colour printer workflow from the OBJ, per README.md.

Usage:  python3 generate_meshes.py     (numpy required; trimesh optional)
Outputs, next to this script: <slug>.stl, <slug>.obj, VERIFICATION.md
"""

from __future__ import annotations

import struct
from collections import Counter
from pathlib import Path

import numpy as np

OUT_DIR = Path(__file__).resolve().parent
HEIGHT_MM = 220.0          # dress height: 22 cm at 1:4 (110 cm wearer)
N_THETA = 192              # angular segments (divisible by stripe counts)

# ---------------------------------------------------------------- palettes
def hex_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]

CELESTE = hex_rgb("#75AADB")   # Argentine celeste
IVORY   = hex_rgb("#F5EFE0")
CRIMSON = hex_rgb("#C8102E")   # Polish crimson
MARIGOLD = hex_rgb("#F2A900")
MAGENTA = hex_rgb("#D1006C")   # Mexican rosa/magenta
NAVY    = hex_rgb("#1B2A4A")
BLACK   = hex_rgb("#1A1A1A")   # vest

# ------------------------------------------------------------------- dresses
# profile: (z_mm, radius_mm) control points, hem (z=0) to neckline (z=220).
# Tier ledges appear as a radius drop over a 2 mm rise (e.g. 44->46 mm).
BODICE = [(132, 32), (150, 34), (175, 40), (195, 41), (210, 36), (220, 27)]

DRESSES = {
    "argentina-mexico": dict(
        label="Argentina-Mexico: fitted bodice + wide 3-tier flared skirt",
        profile=[(0, 88), (12, 86), (28, 79), (40, 74), (44, 72), (46, 65),
                 (65, 59), (80, 57), (84, 55), (86, 49), (102, 44),
                 (118, 41), (126, 34)] + BODICE,
        tier_bounds=[46, 86, 126],            # skirt tiers, bottom -> top
        tier_colours=[CELESTE, IVORY, MAGENTA],
        hem_trim=MARIGOLD, waistband=MARIGOLD,
        bodice_colour=CELESTE, front_panel=IVORY, front_trim=MARIGOLD,
        vest=False, apron=False, sash=False, striped=False,
        ruffle_freq=18, ruffle_amp=0.045,
    ),
    "argentina-poland": dict(
        label="Argentina-Poland: vest + gathered striped skirt + apron panel",
        profile=[(0, 80), (20, 75), (45, 66), (70, 58), (95, 49), (110, 42),
                 (126, 34)] + BODICE,
        tier_bounds=[126],
        tier_colours=[IVORY],                 # overridden by stripes
        hem_trim=NAVY, waistband=NAVY,
        bodice_colour=BLACK, front_panel=IVORY, front_trim=CRIMSON,
        vest=True, apron=True, sash=False, striped=True,
        ruffle_freq=24, ruffle_amp=0.035,     # gathers
    ),
    "poland-mexico": dict(
        label="Poland-Mexico: vest + tiered flared skirt + apron",
        profile=[(0, 84), (12, 82), (28, 75), (40, 70), (44, 68), (46, 61),
                 (65, 56), (80, 54), (84, 52), (86, 46), (102, 42),
                 (118, 40), (126, 34)] + BODICE,
        tier_bounds=[46, 86, 126],
        tier_colours=[CRIMSON, MAGENTA, MARIGOLD],
        hem_trim=IVORY, waistband=NAVY,
        bodice_colour=BLACK, front_panel=IVORY, front_trim=CRIMSON,
        vest=True, apron=True, sash=False, striped=False,
        ruffle_freq=18, ruffle_amp=0.045,
    ),
    "three-homelands": dict(
        label="Three Homelands: vest + 3-tier skirt + sash band + apron",
        profile=[(0, 86), (12, 84), (28, 77), (40, 72), (44, 70), (46, 63),
                 (65, 58), (80, 56), (84, 54), (86, 48), (102, 43),
                 (118, 41), (126, 34)] + BODICE,
        tier_bounds=[46, 86, 126],
        tier_colours=[CELESTE, CRIMSON, MAGENTA],
        hem_trim=MARIGOLD, waistband=CRIMSON,
        bodice_colour=BLACK, front_panel=IVORY, front_trim=MARIGOLD,
        vest=True, apron=True, sash=True, striped=False,
        ruffle_freq=18, ruffle_amp=0.045,
    ),
}

WAIST_Z = 126.0
FRONT = np.pi / 2.0        # front of dress faces +Y


# ------------------------------------------------------------------- helpers
def smoothstep(a: float, b: float, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ang_dist(theta, centre):
    """Absolute wrapped angular distance."""
    return np.abs((theta - centre + np.pi) % (2 * np.pi) - np.pi)


def apron_mask(theta, z):
    """1 inside the apron panel (front, hem-ish to waist), 0 outside."""
    a = 1.0 - smoothstep(0.45, 0.62, ang_dist(theta, FRONT))
    zw = smoothstep(14, 22, z) * (1.0 - smoothstep(116, 126, z))
    return a * zw


def front_panel_mask(theta):
    return 1.0 - smoothstep(0.40, 0.52, ang_dist(theta, FRONT))


def profile_radius(profile, z):
    zs = np.array([p[0] for p in profile], dtype=float)
    rs = np.array([p[1] for p in profile], dtype=float)
    return np.interp(z, zs, rs)


def z_levels(cfg) -> np.ndarray:
    levels = set(np.arange(0, HEIGHT_MM + 1, 2.0).tolist())
    levels.update(float(p[0]) for p in cfg["profile"])
    # colour / relief boundaries worth a ring exactly on the edge
    levels.update([6, 14, 22, 116, 126, 128, 132, 140, 142, 145, 205, 215])
    return np.array(sorted(z for z in levels if 0 <= z <= HEIGHT_MM))


def vertex_colour(cfg, theta, z):
    """Palette colour for one vertex, by region. Order = paint order."""
    d_front = ang_dist(theta, FRONT)

    if cfg["sash"] and 128 <= z <= 142:                    # sash band
        return MARIGOLD if 133 <= z <= 137 else CRIMSON
    if cfg["apron"] and z < WAIST_Z:
        m = float(apron_mask(theta, z))
        if m > 0.88:
            return IVORY                                   # apron field
        if m > 0.45:
            return CRIMSON                                 # apron border
    if z >= 132:                                           # bodice / vest
        if d_front < 0.40:
            return cfg["front_panel"]
        if d_front < 0.52:
            return cfg["front_trim"]
        return cfg["bodice_colour"]
    if z >= WAIST_Z:                                       # waistband
        return cfg["waistband"]
    if z < 6:                                              # hem trim
        return cfg["hem_trim"]
    if cfg["striped"]:                                     # celeste/ivory stripes
        stripe = int(theta / (2 * np.pi) * 24) % 2
        return CELESTE if stripe == 0 else IVORY
    for bound, colour in zip(cfg["tier_bounds"], cfg["tier_colours"]):
        if z < bound:
            return colour
    return cfg["tier_colours"][-1]


# --------------------------------------------------------------------- build
def build_dress(cfg):
    zs = z_levels(cfg)
    thetas = np.linspace(0, 2 * np.pi, N_THETA, endpoint=False)
    verts, colours = [], []

    for z in zs:
        r_base = float(profile_radius(cfg["profile"], z))
        # cross-section: near-round skirt -> elliptical bodice
        ellipt = 0.95 - 0.23 * float(smoothstep(120, 170, z))
        # ruffle/gather amplitude: skirt only, peaking at tier hems + hem
        skirt = 1.0 - float(smoothstep(118, 130, z))
        hem_peak = max(
            [float(np.exp(-((z - b) / 14.0) ** 2))
             for b in [0.0] + [float(b) for b in cfg["tier_bounds"][:-1]]]
            or [0.0])
        amp = cfg["ruffle_amp"] * skirt * (0.35 + 0.65 * hem_peak)
        phase = 0.015 * z                                  # gentle twist

        for th in thetas:
            r = r_base * (1.0 + amp * np.sin(cfg["ruffle_freq"] * th + phase))
            x, y = r * np.cos(th), r * ellipt * np.sin(th)
            # --- relief on the same surface (keeps one manifold solid) ---
            relief = 0.0
            if cfg["apron"]:
                relief += 3.0 * float(apron_mask(th, z))   # apron panel
            if cfg["vest"]:
                relief += 1.2 * float(smoothstep(132, 140, z)) \
                    * float(1.0 - smoothstep(205, 215, z)) \
                    * (1.0 - float(front_panel_mask(th)))  # vest shell
            if cfg["sash"]:
                relief += 4.5 * float(smoothstep(126, 131, z)) \
                    * float(1.0 - smoothstep(140, 145, z))  # sash band
            x += relief * np.cos(th)
            y += relief * np.sin(th)
            verts.append((x, y, float(z)))
            colours.append(vertex_colour(cfg, th, float(z)))

    n_rings = len(zs)
    faces = []
    for i in range(n_rings - 1):                           # lofted side wall
        for j in range(N_THETA):
            j1 = (j + 1) % N_THETA
            a, b = i * N_THETA + j, i * N_THETA + j1
            c, d = (i + 1) * N_THETA + j1, (i + 1) * N_THETA + j
            faces.append((a, b, c))
            faces.append((a, c, d))

    bottom_c = len(verts); verts.append((0.0, 0.0, 0.0))
    colours.append(cfg["hem_trim"])
    top_c = len(verts); verts.append((0.0, 0.0, HEIGHT_MM))
    colours.append(cfg["front_panel"])
    top0 = (n_rings - 1) * N_THETA
    for j in range(N_THETA):
        j1 = (j + 1) % N_THETA
        faces.append((bottom_c, j1, j))                    # bottom cap (-z)
        faces.append((top_c, top0 + j, top0 + j1))         # top cap (+z)

    V = np.array(verts, dtype=float)
    F = np.array(faces, dtype=np.int64)
    C = np.array(colours, dtype=float)
    if signed_volume(V, F) < 0:                            # enforce outward
        F = F[:, ::-1]
    return V, F, C


# ------------------------------------------------------------------ checking
def signed_volume(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)


def check_mesh(V, F):
    edges = Counter()
    for tri in F:
        for u, v in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            edges[(min(u, v), max(u, v))] += 1
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    areas = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    return dict(
        vertices=len(V), triangles=len(F),
        watertight=all(n == 2 for n in edges.values()),
        manifold_edges=all(n == 2 for n in edges.values()),
        euler=len(V) - len(edges) + len(F),
        degenerate=int((areas < 1e-9).sum()),
        volume_mm3=abs(signed_volume(V, F)),
        bounds_mm=(V.max(axis=0) - V.min(axis=0)),
        bbox_min=V.min(axis=0), bbox_max=V.max(axis=0),
    )


def trimesh_check(path):
    """Cross-check a written file with trimesh, if it is installed."""
    try:
        import trimesh
    except ImportError:
        return None
    m = trimesh.load(path, force="mesh")
    return dict(watertight=bool(m.is_watertight),
                winding=bool(m.is_winding_consistent),
                volume_mm3=float(abs(m.volume)),
                triangles=int(len(m.faces)))


# -------------------------------------------------------------------- output
def write_binary_stl(path, V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    with open(path, "wb") as fh:
        fh.write(b"Stylised solid dress form, 1:4 scale, units mm".ljust(80, b" "))
        fh.write(struct.pack("<I", len(F)))
        for i in range(len(F)):
            fh.write(struct.pack("<12fH", *n[i], *a[i], *b[i], *c[i], 0))


def write_obj(path, slug, cfg, V, F, C):
    with open(path, "w") as fh:
        fh.write(f"# {cfg['label']}\n")
        fh.write("# Stylised SOLID dress form for 3D printing (no cloth drape).\n")
        fh.write("# 1:4 doll scale, dress height 220 mm, units millimetres.\n")
        fh.write("# Per-vertex colours: v x y z r g b (0..1).\n")
        fh.write(f"o {slug}\n")
        for (x, y, z), (r, g, b) in zip(V, C):
            fh.write(f"v {x:.4f} {y:.4f} {z:.4f} {r:.4f} {g:.4f} {b:.4f}\n")
        for tri in F:
            fh.write(f"f {tri[0] + 1} {tri[1] + 1} {tri[2] + 1}\n")


def main():
    rows = []
    for slug, cfg in DRESSES.items():
        V, F, C = build_dress(cfg)
        stl, obj = OUT_DIR / f"{slug}.stl", OUT_DIR / f"{slug}.obj"
        write_binary_stl(stl, V, F)
        write_obj(obj, slug, cfg, V, F, C)
        chk = check_mesh(V, F)
        tm = trimesh_check(stl)
        rows.append((slug, cfg, chk, tm))
        print(f"{slug}: {chk['triangles']} tris, watertight={chk['watertight']}, "
              f"euler={chk['euler']}, vol={chk['volume_mm3'] / 1000:.1f} cm3, "
              f"bounds={np.round(chk['bounds_mm'], 1)} mm"
              + (f", trimesh watertight={tm['watertight']}" if tm else
                 ", trimesh not installed (own checks only)"))
        assert chk["watertight"] and chk["euler"] == 2 and chk["degenerate"] == 0, slug
        if tm:
            assert tm["watertight"] and tm["winding"], slug

    lines = [
        "# Mesh verification",
        "",
        "Generated by `generate_meshes.py`. Scale **1:4** (110 cm wearer ->",
        "27.5 cm figure; dress only **220 mm** tall). Units: **millimetres**.",
        "Each dress is a stylised **solid** dress form (flat-capped top and",
        "bottom), not a cloth simulation. Apron / vest / sash are relief +",
        "vertex colour on the single surface, not separate intersecting",
        "shells, so manifoldness is preserved by construction.",
        "",
        "| Dress | Triangles | Vertices | Watertight (own edge check) | "
        "Watertight (trimesh, STL) | Winding consistent (trimesh) | "
        "Euler V-E+F | Degenerate tris | Volume (cm3) | Bounding box X x Y x Z (mm) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for slug, cfg, chk, tm in rows:
        bb = " x ".join(f"{v:.1f}" for v in chk["bounds_mm"])
        lines.append(
            f"| `{slug}` | {chk['triangles']:,} | {chk['vertices']:,} | "
            f"{'yes' if chk['watertight'] else 'NO'} | "
            f"{('yes' if tm['watertight'] else 'NO') if tm else 'not run'} | "
            f"{('yes' if tm['winding'] else 'NO') if tm else 'not run'} | "
            f"{chk['euler']} | {chk['degenerate']} | "
            f"{chk['volume_mm3'] / 1000:.1f} | {bb} |")
    lines += [
        "",
        "Checks: every undirected edge shared by exactly 2 triangles",
        "(watertight/manifold), Euler characteristic 2 (single closed",
        "genus-0 solid), no zero-area triangles, positive signed volume",
        "with outward winding. Where trimesh is installed, the written STL",
        "is reloaded and checked with `is_watertight` /",
        "`is_winding_consistent`; the table above records that result.",
        "OBJ files share the identical vertices/faces, plus per-vertex",
        "colours, so the same verdict applies to them.",
        "",
        "Note on volume: this is the volume of the solid form. Sliced with",
        "normal infill (e.g. 10-15%) the printed part uses far less",
        "material; do not print 100% solid unless a heavy display piece",
        "is wanted.",
        "",
    ]
    (OUT_DIR / "VERIFICATION.md").write_text("\n".join(lines))
    print("Wrote STL + OBJ per dress and VERIFICATION.md to", OUT_DIR)


if __name__ == "__main__":
    main()
