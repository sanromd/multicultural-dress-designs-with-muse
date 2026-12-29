#!/usr/bin/env python3
"""Generate counted cross-stitch charts, transfer outlines, placement diagrams,
README.md and VERIFICATION.md for the multicultural dress project.

Stdlib only. Run:  python3 generate_charts.py
Motifs are explicit stitch grids (one character = one cross stitch, '.' = no
stitch / ground fabric). Charts are NOT to scale (readability); transfer
outlines ARE to scale when printed at 100% (width/height given in mm).
Base fabric: 14-count Aida, or 28-count evenweave linen stitched over 2
threads (same finished size). Finished cm = stitches / count * 2.54.
"""
import math
import os
import xml.etree.ElementTree as ET
from collections import Counter
from html import escape

BASE = os.path.dirname(os.path.abspath(__file__))
COUNT = 14  # stitches per inch

# char -> (colour name, DMC stranded cotton code, approx. hex, chart symbol)
# DMC codes are real; hex values are screen approximations of the skeins.
PALETTE = {
    "W": ("warm white", "B5200", "#fffef7", "\u25cb"),
    "c": ("celeste, pale (Delft blue pale)", "800", "#b7d3ea", "\u25bd"),
    "C": ("celeste (SPEC #75AADB; DMC 799 approx.)", "799", "#75aadb", "\u25b2"),
    "B": ("cornflower blue (Delft blue dark)", "798", "#2f5aa8", "\u25c6"),
    "N": ("deep navy (SPEC #1E3A5F; DMC 823 approx.)", "823", "#1e3a5f", "\u25a0"),
    "R": ("Polish crimson (SPEC #B01E32; DMC 321 approx.)", "321", "#b01e32", "\u25cf"),
    "M": ("bougainvillea magenta (SPEC #C2187A; DMC 602 approx.)", "602", "#c2187a", "\u2665"),
    "P": ("pale pink (cranberry very light)", "605", "#f2a7bb", "\u2661"),
    "Y": ("marigold (SPEC #F2A900; DMC 972 approx.)", "972", "#f2a900", "\u2605"),
    "O": ("terracotta (SPEC #C65D3B; DMC 921 approx.)", "921", "#c65d3b", "\u25c7"),
    "G": ("leaf green (SPEC #2E7D4F; DMC 702 approx.)", "702", "#2e7d4f", "\u271a"),
    "g": ("light green (chartreuse)", "703", "#9db33c", "\u25b3"),
    "S": ("wheat gold (old gold medium)", "729", "#c19a3d", "\u25c8"),
    "K": ("ink black-navy (SPEC #1A1E2E; DMC 310 approx.)", "310", "#1a1e2e", "\u2716"),
}

# ---------------------------------------------------------------------------
# Explicit stitch grids. One character per stitch; '.' = unstitched ground.
# ---------------------------------------------------------------------------
MATRICES = {
 'sun': ['.......Y.......',
 '.......Y.......',
 '..Y....Y....Y..',
 '...Y..OOO..Y...',
 '.....OYYYO.....',
 '....OYYYYYO....',
 '...OYYYYYYYO...',
 'YYYOYYYYYYYOYYY',
 '...OYYYYYYYO...',
 '....OYYYYYO....',
 '.....OYYYO.....',
 '...Y..OOO..Y...',
 '..Y....Y....Y..',
 '.......Y.......',
 '.......Y.......'],'china': ['..............................RRR..............................',
           '..............................RRR..............................',
           '.............................RRPRR.............................',
           '........................RRRR.RPPPR.RRRR........................',
           '........................RRPR.RPPPR.RPRR........................',
           '........................RPPPR.PPP.RPPPR........................',
           '........................RRPPPRRRRRPPPRR........................',
           '..........................RPPRRRRRPPR..........................',
           '..C...C................RRR.RRYYYYYRR.RRR................C...C..',
           '..CC.CC...MMM...MMM..RRRPPPRRYOKOYRRPPPRRR..YYY...YYY...CC.CC..',
           '..Cc.cC...MPPM.MPPM..RRPPPPRRYKKKYRRPPPPRR..YOOY.YOOY...Cc.cC..',
           '.C.CNC.C..MPPM.MPPM..RRRPPPRRYOKOYRRPPPRRR..YOOY.YOOY..C.CNC.C.',
           'CccNWNccC.MMPMMMPMM....RRR.RRYYYYYRR.RRR....YYOYYYOYY.CccNWNccC',
           '.C.CNC.C.M.MMMKMMM.M......RPPRRRRRPPR......Y.YYYKYYY.Y.C.CNC.C.',
           '..Cc.cC..MPMMKKKMMPMMM..RRPPPRRRRRPPPRR..YYYOYYKKKYYOY..Cc.cC..',
           '..CC.CCMPPPPKKYKKPPPMM..RPPPR.PPP.RPPPR..YYOOOKKRKKOOOYYCC.CC..',
           '..C...CMMMPMMKKKMMPMMM..RRPR.RPPPR.RPRR..YYYOYYKKKYYOYYYC...C..',
           '.........M.MMMKMMM.M....RRRR.RPPPR.RRRR....Y.YYYKYYY.Y.........',
           '..........MMPMMMPMM..........RRPRR..........YYOYYYOYY..........',
           '..........MPPM.MPPM...........RRR...........YOOY.YOOY..........',
           '..........MPPM.MPPMG..........RRR..........GYOOY.YOOY..........',
           '..........MMM...MMMGGG.........G.........GGGYYY...YYY..........',
           '...............GGggGG.GGG......G......GGG.GGggGG...............',
           '.............GGggggGG....GGG...G...GGG....GGggggGG.............',
           '...........GGgggggGG.......GGGGGGGGG.......GGgggggGG...........',
           '..........GGggggGG............GGG............GGggggGG..........',
           '..........GGggGGG..............G..............GGGggGG..........',
           '..........GGGGG................G................GGGGG..........',
           '...............................G...............................'],
 'combined': ['......................R......................',
              '.....................RRR.....................',
              '....................RRRRR....................',
              '...................RRPPPRR...................',
              '...................RRPPPRR...................',
              '.............RRRRR..RPPPR..RRRRR.............',
              '.............RRRRRR.RPPPR.RRRRRR.............',
              '.............RRPPPRRRRRRRRRPPPRR.............',
              '.............RRPPPPRRRRRRRPPPPRR.............',
              '..............RRPPPRKKKKKRPPPRR..............',
              '...............RRRRRKYKYKRRRRR...............',
              '.................RRRKKYKKRRR.................',
              '...............RRRRRKYKYKRRRRR...............',
              '....BB...BB...RRPPPRKKKKKRPPPRR...YY...YY....',
              '...BBBB.BBBB.RRPPPPRRRRRRRPPPPRR.YYYY.YYYY...',
              '...BCCB.BCCB.RRPPPRRRRRRRRRPPPRR.YOOY.YOOY...',
              '...BBCCBCCBB.RRRRRR.RPPPR.RRRRRR.YYOOYOOYY...',
              '.....BBBBB...RRRRR..RPPPR..RRRRR...YYYYY.....',
              '.BBBBBNNNBBBBB.....RRPPPRR.....YYYYYKKKYYYYY.',
              'BBCCCBNWNBCCCBB....RRPPPRR....YYOOOYKRKYOOOYY',
              '.BBBBBNNNBBBBB......RRRRR......YYYYYKKKYYYYY.',
              '.....BBBBB...........RRR...........YYYYY.....',
              '...BBCCBCCBB..........G..........YYOOYOOYY...',
              '...BCCB.BCCB..........G..........YOOY.YOOY...',
              '...BBBB.BBBB..MMM.....G.....MMM..YYYY.YYYY...',
              '....BB...BBG..MPM.....G.....MPM..GYY...YY....',
              '............GGMMM.....G.....MMMGG............',
              '.............GMMM.....G.....MMMG.............',
              '...........GGGMMMGG...G...GGMMMGGG...........',
              '.........GGGgggG...GGGGGGG...GgggGGG.........',
              '........GGggggGG.....GGG.....GGggggGG........',
              '......GGgggggGG.......G.......GGgggggGG......',
              '.....GGggggGG.........G.........GGggggGG.....',
              '.....GgggGGG..........G..........GGGgggG.....',
              '....GGGGGG............G............GGGGGG....',
              '.....GGG..............G..............GGG.....',
              '......................G......................'],
 'guarda': ['NNCCNNCNNCCNNNCCNNCNNCCNN',
            'WWWWWWWWWWWWWWWWWWWWWWWWW',
            'WWCCWWWWWCCWWWCCWWWWWCCWW',
            'NcccccccccccNcccccccccccN',
            'CNcccccccccNCNcccccccccNC',
            'WCNcccccccNCWCNcccccccNCW',
            'YWCNccNccNCWYWCNccNccNCWY',
            'YYWCNNYNNCWYYYWCNNYNNCWYY',
            'YWCNccNccNCWYWCNccNccNCWY',
            'WCNcccccccNCWCNcccccccNCW',
            'CNcccccccccNCNcccccccccNC',
            'NcccccccccccNcccccccccccN',
            'WWCCWWWWWCCWWWCCWWWWWCCWW',
            'WWWWWWWWWWWWWWWWWWWWWWWWW',
            'NNCCNNCNNCCNNNCCNNCNNCCNN'],
 'guarda_variant': ['KKRRKKRKKRRKKKRRKKRKKRRKK',
                    'WWWWWWWWWWWWWWWWWWWWWWWWW',
                    'WWRRWWWWWRRWWWRRWWWWWRRWW',
                    'KWWWWWWWWWWWKWWWWWWWWWWWK',
                    'RKWWWWWWWWWKRKWWWWWWWWWKR',
                    'YRKWWWWWWWKRYRKWWWWWWWKRY',
                    'CYRKWWKWWKRYCYRKWWKWWKRYC',
                    'CCYRKKCKKRYCCCYRKKCKKRYCC',
                    'CYRKWWKWWKRYCYRKWWKWWKRYC',
                    'YRKWWWWWWWKRYRKWWWWWWWKRY',
                    'RKWWWWWWWWWKRKWWWWWWWWWKR',
                    'KWWWWWWWWWWWKWWWWWWWWWWWK',
                    'WWRRWWWWWRRWWWRRWWWWWRRWW',
                    'WWWWWWWWWWWWWWWWWWWWWWWWW',
                    'KKRRKKRKKRRKKKRRKKRKKRRKK'],
 'oaxaca': ['......................R......................',
            '.....................RRR.....................',
            '....................RRPRR....................',
            '...............RRR..RPPPR..RRR...............',
            '..............RRRRR.RPPPR.RRRRR..............',
            '..............RRPPRR.PPP.RRPPRR..............',
            '..............RRPPPRRRPRRRPPPRR..............',
            '...............RRPPPRRRRRPPPRR...............',
            '................RRPRRRYRRRPRR................',
            '.............RRR.RRRYYOYYRRR.RRR.............',
            '............RRPPPRRRYOKOYRRRPPPRR............',
            '...........RRPPPPPRYOKKKOYRPPPPPRR...........',
            '............RRPPPRRRYOKOYRRRPPPRR............',
            '....MM...MM..RRR.RRRYYOYYRRR.RRR..YY...YY....',
            '...MMMM.MMMM....RRPRRRYRRRPRR....YYYY.YYYY...',
            '...MPPM.MPPM...RRPPPRRRRRPPPRR...YOOY.YOOY...',
            '...MMPPMPPMM..RRPPPRRRPRRRPPPRR..YYOOYOOYY...',
            '.....MMMMM....RRPPRR.PPP.RRPPRR....YYYYY.....',
            '.MMMMMKKKMMMMMRRRRR.RPPPR.RRRRRYYYYYKKKYYYYY.',
            'MMPPPMKYKMPPPMMRRR..RPPPR..RRRYYOOOYKRKYOOOYY',
            '.MMMMMKKKMMMMM......RRPRR......YYYYYKKKYYYYY.',
            '.....MMMMM...........RRR...........YYYYY.....',
            '...MMPPMPPMM..........R..........YYOOYOOYY...',
            '...MPPM.MPPM..........G..........YOOY.YOOY...',
            '...MMMM.MMMM..........G..........YYYY.YYYY...',
            '....MM...MMG..........G..........GYY...YY....',
            '............GGG.......G.......GGG............',
            '.............GGGG.....G.....GGGG.............',
            '...........GGGGGGGG...G...GGGGGGGG...........',
            '.........GGGgggG...GGGGGGG...GgggGGG.........',
            '........GGggggGG.....GGG.....GGggggGG........',
            '......GGgggggGG.......G.......GGgggggGG......',
            '.....GGggggGG.........G.........GGggggGG.....',
            '.....GgggGGG..........G..........GGGgggG.....',
            '....GGGGGG............G............GGGGGG....',
            '.....GGG..............G..............GGG.....',
            '......................G......................'],
 'polish': ['..................R..................',
            '................RRRRR................',
            '................RRPRR................',
            '................RPPPR................',
            '...........RRRR.RPPPR.RRRR...........',
            '..........RRRPRR.PPP.RRPRRR..........',
            '....SS....RRPPPPRRRRRPPPPRR....SS....',
            '...SSS.....RRPPPRKKKRPPPRR.....SSS...',
            'YYSSS......RRRRRKYKYKRRRRR......SSSYY',
            'YYY...........RRKKYKKRR...........YYY',
            '.YY.SS.....RRRRRKYKYKRRRRR.....SS.YY.',
            '..SSSS.....RRPPPRKKKRPPPRR.....SSSS..',
            'YYSSS.....RRPPPPRRRRRPPPPRR.....SSSYY',
            'YYY.......RRRPRR.PPP.RRPRRR.......YYY',
            '.YY.SS.....RRRR.RPPPR.RRRR.....SS.YY.',
            '..SSSS....B.....RPPPR.....B....SSSS..',
            'YYSSS....BBB....RRPRR....BBB....SSSYY',
            'YYY...BB.BCB.BB.RRRRR.BB.BCB.BB...YYY',
            '.YY.SSBCC.C.CCB...R...BCC.C.CCBSS.YY.',
            '..SSS..CCBBBCC....G....CCBBBCC..SSS..',
            'YYSSSBB.BNNNB.BB..G..BB.BNNNB.BBSSSYY',
            'YYYSBBCCBNWNBCCBB.G.BBCCBNWNBCCBBSYYY',
            '.YYS.BB.BNNNB.BB..G..BB.BNNNB.BB.SYY.',
            '...S...CCBBBCC....G....CCBBBCC...S...',
            '...S..BCC.C.CMMM..G..MMMC.C.CCB..S...',
            '...S..BB.BCB.MPM..G..MPM.BCB.BB..S...',
            '...S.....BBB.MMM..G..MMM.BBB.....S...',
            '...S......B.GMMM..G..MMMG.B......S...',
            '...S.........MMM..G..MMM.........S...',
            '...S........GGGGG.G.GGGGG........S...',
            '...S......GGGggGG.G.GGggGGG......S...',
            '...S.....GGggggGG.G.GGggggGG.....S...',
            '.......GGgggggGG.GGG.GGgggggGG.......',
            '......GGggggGG....G....GGggggGG......',
            '......GGggGGG.....G.....GGGggGG......',
            '......GGGGG.......G.......GGGGG......',
            '..................G..................',
            '............RR....G....RR............',
            '...........RRRRR.NNN.RRRRR...........',
            '............RRRRRNNNRRRRR............',
            '.............RRRRNNNRRRR.............',
            '...............RR...RR...............'],
 'sprig': ['........RRR........',
           '........RPR........',
           '.....R..PPP..R.....',
           '....RRR.RPR.RRR....',
           '....RPPRRRRRPPR....',
           '....RRPRKKKRPRR....',
           '......RRKYKRR......',
           '....RRPRKKKRPRR....',
           '..B.RPPRRRRRPPR.B..',
           '..BBRRR.RPR.RRRBB..',
           '..BC.R..PPP..R.CB..',
           '.B.BNB.BRPRB.BNB.B.',
           'BCCNWN.CRRRC.NWNCCB',
           '.B.BNB.B.G.B.BNB.B.',
           '..BC.CB..G..BC.CB..',
           '..BB.BB..G..BB.BB..',
           '..B..GB..G..BG..B..',
           '.....GGGGGGGGG.....',
           '....GggGGGGGggG....',
           '..GGgggGGGGGgggGG..',
           '..GgggG..G..GgggG..',
           '.GGGGG...G...GGGGG.',
           '.........G.........']}

MOTIFS = {
    "china-poblana-yoke-spray": dict(
        matrix="china", title="China poblana / Oaxaca floral spray",
        placement="Blouse yoke, centred on chest",
        guidance=["Counted cross stitch, 2 strands on 14ct Aida (or waste canvas on the blouse).",
                  "Optional: replace the black centre crosses of the big flower with French knots (2 strands, 2 wraps).",
                  "Free-embroidery version: satin-stitch petals, stem-stitch stems, French-knot centres (see transfer outline)."],
        transfer=dict(flowers=[(31, 10, 9.5, 8), (14, 15, 6.5, 6), (48, 15, 6.5, 6), (4, 12, 4, 6), (58, 12, 4, 6)],
                      leaves=[(15, 24, -30), (47, 24, 30)],
                      stems=[[(31, 17), (31, 28)], [(31, 25), (15, 19)], [(31, 25), (47, 19)]]),
    ),
    "guarda-pampa-band": dict(
        matrix="guarda", title="Guarda pampa geometric band (celeste)",
        placement="Sash and/or skirt hem band; tile the repeat",
        guidance=["SPEC band depth is 5 cm (sash/apron) to 6 cm (hem): work each chart square as a",
                  "2 x 2 block of crosses on 14ct (or one cross per square on 7ct). Band then measures",
                  "5.4 cm deep, repeat 8.7 cm, central diamond about 3.3 cm wide (SPEC: 3 cm).",
                  "Mount on a 6 cm navy sash ground for the hem/sash version. Ground colour is stitched.",
                  "Repeat step is 24 chart squares: first/last columns identical, overlap the shared",
                  "column when tiling. Credit Mapuche/Ranquel guarda origin (SPEC)."],
        repeat_step=24, transfer=None,
    ),
    "guarda-pampa-band-variant": dict(
        matrix="guarda_variant", title="Guarda pampa geometric band (crimson/black variant)",
        placement="Sash and/or skirt hem band; tile the repeat",
        guidance=["Same stepped-diamond geometry, recoloured crimson/ink/celeste for the Polish reds.",
                  "Work each square as a 2 x 2 block on 14ct for the SPEC 5 cm apron register",
                  "(5.4 cm deep, 8.7 cm repeat). Repeat step 24 squares, shared edge column."],
        repeat_step=24, transfer=None,
    ),
    "polish-floral-sprig": dict(
        matrix="polish", title="Polish floral sprig (poppy, cornflowers, wheat)",
        placement="Apron lower register / vest front panels (SPEC dresses 2-3)",
        guidance=["Counted cross stitch, 2 strands. The sprig is left-right symmetric in shape and colour.",
                  "Optional: French knots for the marigold dots in the poppy centre.",
                  "Free version: satin-stitch poppy/cornflower petals and leaves, stem-stitch stems,",
                  "straight-stitch wheat grains angled off the stalk (see transfer outline)."],
        transfer=dict(flowers=[(18, 9, 8, 6), (10, 21, 5.5, 8), (26, 21, 5.5, 8)],
                      leaves=[(11, 32, -30), (25, 32, 30)],
                      stems=[[(18, 15), (18, 39)], [(18, 33), (10, 25)], [(18, 33), (26, 25)],
                             [(2, 11), (3, 31)], [(34, 11), (33, 31)]]),
    ),
    "oaxaca-floral-spray": dict(
        matrix="oaxaca", title="Oaxaca floral spray",
        placement="Blouse front / yoke, centred",
        guidance=["Counted cross stitch, 2 strands. Bold solid petals in the china poblana manner;",
                  "magenta flower left, marigold right, crimson centre flower.",
                  "Optional French knots in the flower centres; free version in satin + stem stitch",
                  "from the transfer outline."],
        transfer=dict(flowers=[(22, 11, 10, 8), (7, 19, 6.5, 6), (37, 19, 6.5, 6)],
                      leaves=[(10, 31, -30), (34, 31, 30)],
                      stems=[[(22, 19), (22, 36)], [(22, 30), (8, 24)], [(22, 30), (36, 24)]]),
    ),
    "polish-floral-sprig-small": dict(
        matrix="sprig", title="Polish floral sprig, small (apron)",
        placement="Apron pocket / apron front, centred; also cuffs in pairs",
        guidance=["Counted cross stitch, 2 strands. Miniature of the Polish sprig:",
                  "poppy over two cornflowers. Symmetric; stitch two mirrored for cuffs if wanted",
                  "(the chart itself is already symmetric, so no mirroring is needed)."],
        transfer=dict(flowers=[(9, 6, 5.5, 6), (4, 12, 4, 6), (14, 12, 4, 6)],
                      leaves=[(5, 19, -30), (13, 19, 30)],
                      stems=[[(9, 10), (9, 22)], [(9, 19), (4, 15)], [(9, 19), (14, 15)]]),
    ),
    "combined-floral-spray": dict(
        matrix="combined", title="Combined floral spray (poppy, cornflower, marigold)",
        placement="Apron front, centred (SPEC dress 4: rose + Oaxaca on apron)",
        guidance=["Counted cross stitch, 2 strands. Poppy centre (Poland), cornflower left (Poland),",
                  "marigold right (Mexico), magenta buds; celeste appears in the cornflower shading",
                  "and the guarda band below it (Argentina).",
                  "Optional French knots in the poppy centre; free version from the transfer outline."],
        transfer=dict(flowers=[(22, 11, 10, 6), (7, 19, 6.5, 6), (37, 19, 6.5, 6)],
                      leaves=[(10, 31, -30), (34, 31, 30)],
                      stems=[[(22, 19), (22, 36)], [(22, 30), (8, 24)], [(22, 30), (36, 24)]]),
    ),
}

MOTIFS["sun-accent"] = dict(
    matrix="sun", title="Sun-of-May gold accent (optional, SPEC dresses 1/4)",
    placement="One sash end or apron corner - never chest centre",
    guidance=["Counted cross stitch, or satin-stitch disc with 8 straight-stitch rays (SPEC).",
              "15 x 15 sts = 2.7 cm at 14ct, close to the SPEC 2.5 cm; work at 16ct for 2.4 cm.",
              "Gold only (marigold 972 / terracotta 921 shading); never a flag."],
    transfer=None,
)

DRESSES = {
    "argentina-mexico": dict(
        title="Argentina-Mexico dress (5T / 110 cm, age 4)",
        motifs=["china-poblana-yoke-spray", "guarda-pampa-band", "sun-accent"],
        boxes=[("china-poblana-yoke-spray", "yoke spray", 245, 185, 210, 95),
               ("guarda-pampa-band", "guarda sash band (tiled)", 215, 360, 270, 42),
               ("guarda-pampa-band", "guarda hem band (tiled)", 150, 745, 400, 42),
               ("sun-accent", "optional sun, sash end", 500, 415, 70, 60)],
        notes=["Ivory blouse, Oaxaca spray across the yoke (SPEC: 5-flower arc;",
               "chart is the central spray - add sleeve-head flowers to taste).",
               "Navy guarda sash + hem band; optional gold sun on one sash end."],
    ),
    "argentina-poland": dict(
        title="Argentina-Poland dress (5T / 110 cm, age 4)",
        motifs=["polish-floral-sprig", "guarda-pampa-band-variant"],
        boxes=[("polish-floral-sprig", "Polish sprig, apron lower register", 285, 560, 130, 150),
               ("guarda-pampa-band-variant", "guarda band, apron upper register", 215, 460, 270, 42)],
        notes=["Ink vest with Polish roses on front panels (sprig chart, one per panel,",
               "or centred on apron as shown); guarda register across the apron.",
               "No separate sash in SPEC dress 2 - apron ties + vest lacing."],
    ),
    "poland-mexico": dict(
        title="Poland-Mexico dress (5T / 110 cm, age 4)",
        motifs=["oaxaca-floral-spray", "polish-floral-sprig", "polish-floral-sprig-small"],
        boxes=[("oaxaca-floral-spray", "Oaxaca spray on blouse", 255, 180, 190, 110),
               ("polish-floral-sprig", "Polish sprig on vest", 285, 300, 130, 150),
               ("polish-floral-sprig-small", "small sprig on apron", 310, 560, 80, 95)],
        notes=["Oaxaca spray on the blouse, Polish sprig on the vest over it",
               "(stagger vertically so both show), small sprig on the apron."],
    ),
    "three-homelands": dict(
        title="Three-homelands dress (5T / 110 cm, age 4)",
        motifs=["combined-floral-spray", "guarda-pampa-band", "fileteado-scroll-accent", "sun-accent"],
        boxes=[("combined-floral-spray", "combined spray on apron", 250, 470, 200, 115),
               ("guarda-pampa-band", "guarda sash band (tiled)", 215, 360, 270, 42),
               ("guarda-pampa-band", "guarda hem band, tier 3", 150, 745, 400, 42),
               ("fileteado-scroll-accent", "fileteado, vest back (optional)", 275, 200, 150, 50),
               ("sun-accent", "optional sun, sash end", 500, 415, 70, 60)],
        notes=["Combined spray on the short apron, guarda sash + tier-3 hem band,",
               "fileteado scroll optional on vest back (shown front for reference),",
               "optional gold sun on one sash end."],
    ),
}


def cm(stitches, count=COUNT):
    return stitches / count * 2.54


def stats(matrix):
    rows = MATRICES[matrix]
    counts = Counter(ch for row in rows for ch in row if ch != ".")
    return dict(w=len(rows[0]), h=len(rows), counts=counts, total=sum(counts.values()))


def text_colour(hexcol):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#111111" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"


def chart_svg(slug):
    m = MOTIFS[slug]
    rows = MATRICES[m["matrix"]]
    st = stats(m["matrix"])
    cell, ox, oy = 18, 46, 152
    gw, gh = st["w"] * cell, st["h"] * cell
    width = max(ox + gw + 30, 940)
    legend_rows = (len(st["counts"]) + 1) // 2
    height = oy + gh + 70 + legend_rows * 24 + len(m["guidance"]) * 20 + 46
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="sans-serif">',
           f'<rect width="{width}" height="{height}" fill="#fdfdf8"/>',
           f'<text x="30" y="40" font-size="24" font-weight="bold">{escape(m["title"])}</text>',
           f'<text x="30" y="66" font-size="15">{escape(m["placement"])}</text>',
           f'<text x="30" y="90" font-size="15">{st["w"]} x {st["h"]} stitches = '
           f'{cm(st["w"]):.1f} x {cm(st["h"]):.1f} cm on 14ct Aida / 28ct linen over 2. '
           f'{st["total"]} stitches.</text>',
           f'<text x="30" y="112" font-size="15">({cm(st["w"], 11):.1f} x {cm(st["h"], 11):.1f} cm on 11ct; '
           f'{cm(st["w"], 18):.1f} x {cm(st["h"], 18):.1f} cm on 18ct.) Chart not to scale.</text>']
    if "repeat_step" in m:
        out.append(f'<text x="30" y="134" font-size="15" font-weight="bold">Tileable repeat: '
                   f'{m["repeat_step"]} stitches ({cm(m["repeat_step"]):.2f} cm at 14ct) per repeat; '
                   f'edge columns identical - overlap the shared column.</text>')
    # stitch blocks + symbols
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            name, dmc, hexcol, sym = PALETTE[ch]
            out.append(f'<rect class="stitch" x="{ox + x * cell}" y="{oy + y * cell}" '
                       f'width="{cell}" height="{cell}" fill="{hexcol}"/>')
            out.append(f'<text x="{ox + x * cell + cell / 2}" y="{oy + y * cell + cell / 2 + 5}" '
                       f'font-size="12" text-anchor="middle" fill="{text_colour(hexcol)}">{sym}</text>')
    # grid: light every 1, bold every 10, centre marks, axis numbers
    for x in range(st["w"] + 1):
        bold = x % 10 == 0
        out.append(f'<line x1="{ox + x * cell}" y1="{oy}" x2="{ox + x * cell}" y2="{oy + gh}" '
                   f'stroke="{"#333333" if bold else "#cccccc"}" stroke-width="{"1.6" if bold else "0.5"}"/>')
        if bold and x:
            out.append(f'<text x="{ox + x * cell}" y="{oy - 6}" font-size="12" text-anchor="middle">{x}</text>')
    for y in range(st["h"] + 1):
        bold = y % 10 == 0
        out.append(f'<line x1="{ox}" y1="{oy + y * cell}" x2="{ox + gw}" y2="{oy + y * cell}" '
                   f'stroke="{"#333333" if bold else "#cccccc"}" stroke-width="{"1.6" if bold else "0.5"}"/>')
        if bold and y:
            out.append(f'<text x="{ox - 8}" y="{oy + y * cell + 4}" font-size="12" text-anchor="end">{y}</text>')
    cx, cy = ox + gw / 2, oy + gh / 2
    out.append(f'<path d="M{cx - 9} {oy - 14} l9 10 l9 -10 z" fill="#c1272d"/>')
    out.append(f'<path d="M{ox - 14} {cy - 9} l10 9 l-10 9 z" fill="#c1272d"/>')
    # legend
    ly = oy + gh + 42
    out.append(f'<text x="30" y="{ly}" font-size="17" font-weight="bold">Legend (DMC stranded cotton, 2 strands)</text>')
    items = sorted(st["counts"].items(), key=lambda kv: -kv[1])
    for i, (ch, n) in enumerate(items):
        name, dmc, hexcol, sym = PALETTE[ch]
        lx, yy = 30 + (i % 2) * 460, ly + 16 + (i // 2) * 24
        out.append(f'<rect x="{lx}" y="{yy - 13}" width="18" height="18" fill="{hexcol}" stroke="#888888"/>')
        out.append(f'<text x="{lx + 9}" y="{yy + 1}" font-size="12" text-anchor="middle" '
                   f'fill="{text_colour(hexcol)}">{sym}</text>')
        out.append(f'<text x="{lx + 26}" y="{yy + 1}" font-size="13">DMC {dmc} - {escape(name.split("(")[0].strip())} - {n} sts</text>')
    gy = ly + 16 + legend_rows * 24 + 18
    for line in m["guidance"]:
        out.append(f'<text x="30" y="{gy}" font-size="14">{escape(line)}</text>')
        gy += 20
    out.append("</svg>")
    return "\n".join(out) + "\n"


def transfer_svg(slug):
    """Line-art outline at true finished size (mm), for free embroidery."""
    m = MOTIFS[slug]
    st = stats(m["matrix"])
    w_mm, h_mm = cm(st["w"]) * 10, cm(st["h"]) * 10
    t = m["transfer"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_mm:.1f}mm" height="{h_mm:.1f}mm" '
           f'viewBox="0 0 {st["w"]} {st["h"]}">',
           '<!-- Print at 100% for true size. Satin-stitch petals/leaves, stem-stitch stems, '
           'French-knot centres. Centre marks at mid-width/mid-height. -->',
           f'<rect width="{st["w"]}" height="{st["h"]}" fill="none" stroke="#999999" stroke-width="0.15"/>',
           f'<line x1="{st["w"] / 2}" y1="0" x2="{st["w"] / 2}" y2="1.6" stroke="#c1272d" stroke-width="0.25"/>',
           f'<line x1="0" y1="{st["h"] / 2}" x2="1.6" y2="{st["h"] / 2}" stroke="#c1272d" stroke-width="0.25"/>']
    for pts in t["stems"]:
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        out.append(f'<path d="{d}" fill="none" stroke="#222222" stroke-width="0.35"/>')
    for (x, y, rot) in t["leaves"]:
        out.append(f'<path d="M{x - 6} {y} Q{x} {y - 3.4} {x + 6} {y} Q{x} {y + 3.4} {x - 6} {y} Z" '
                   f'transform="rotate({rot} {x} {y})" fill="none" stroke="#222222" stroke-width="0.35"/>')
        out.append(f'<line x1="{x - 6}" y1="{y}" x2="{x + 6}" y2="{y}" '
                   f'transform="rotate({rot} {x} {y})" stroke="#222222" stroke-width="0.2"/>')
    for (x, y, r, petals) in t["flowers"]:
        for k in range(petals):
            a = -90 + k * 360 / petals
            px = x + r * 0.62 * math.cos(math.radians(a))
            py = y + r * 0.62 * math.sin(math.radians(a))
            out.append(f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{r * 0.42:.2f}" ry="{r * 0.27:.2f}" '
                       f'transform="rotate({a:.0f} {px:.2f} {py:.2f})" fill="none" '
                       f'stroke="#222222" stroke-width="0.35"/>')
        out.append(f'<circle cx="{x}" cy="{y}" r="{r * 0.3:.2f}" fill="none" stroke="#222222" stroke-width="0.35"/>')
        for dx, dy in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]:
            out.append(f'<circle cx="{x + dx * r * 0.16:.2f}" cy="{y + dy * r * 0.16:.2f}" '
                       f'r="0.32" fill="#222222"/>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def spiral(cx, cy, r0, r1, turns, phase=0.0, flip=1):
    pts = []
    for i in range(61):
        t = i / 60
        a = phase + flip * t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        pts.append(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}")
    return "M" + " L".join(pts)


def fileteado_svg(annotated=False):
    """Fileteado-inspired scroll + flower, 12 x 4 cm at true size."""
    W, H = 120, 40
    extra = 66 if annotated else 0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" '
           + (f'width="760" height="{300 + extra * 4}" viewBox="0 0 120 {40 + extra}"' if annotated
              else f'width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"') + ' font-family="sans-serif">',
           '<!-- Fileteado scroll accent, 12 x 4 cm. Stem stitch scrolls, satin flower/leaves, '
           'French-knot dots, chain-stitch banner line. Mirror for the other sash end. -->']
    if annotated:
        out.append('<text x="2" y="-2" font-size="5" font-weight="bold"></text>')
    s = 'fill="none" stroke="#222222" stroke-width="0.8"'
    out.append(f'<path d="M4 30 Q30 12 58 24 T116 22" {s}/>')
    out.append('<path d="M4 34 Q30 16 58 28 T116 26" fill="none" stroke="#222222" stroke-width="0.4"/>')
    out.append(f'<path d="{spiral(20, 20, 1.5, 9, 1.6)}" {s}/>')
    out.append(f'<path d="{spiral(100, 16, 1.5, 7.5, 1.6, flip=-1)}" {s}/>')
    out.append(f'<path d="{spiral(78, 27, 1, 5, 1.4)}" {s}/>')
    # flower at x=52
    for k in range(6):
        a = -90 + k * 60
        px, py = 52 + 6.5 * math.cos(math.radians(a)), 17 + 6.5 * math.sin(math.radians(a))
        out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="5" ry="3.2" '
                   f'transform="rotate({a} {px:.1f} {py:.1f})" {s}/>')
    out.append(f'<circle cx="52" cy="17" r="3.4" {s}/>')
    for dx, dy in [(0, 0), (-1.6, 0), (1.6, 0), (0, -1.6), (0, 1.6)]:
        out.append(f'<circle cx="{52 + dx}" cy="{17 + dy}" r="0.9" fill="#222222"/>')
    for (x, y, rot) in [(36, 26, -35), (68, 12, 25), (88, 30, -20)]:
        out.append(f'<path d="M{x - 8} {y} Q{x} {y - 4.5} {x + 8} {y} Q{x} {y + 4.5} {x - 8} {y} Z" '
                   f'transform="rotate({rot} {x} {y})" {s}/>')
    for (x, y) in [(10, 8), (30, 7), (70, 33), (108, 32), (44, 34)]:
        out.append(f'<circle cx="{x}" cy="{y}" r="1.3" fill="#222222"/>')
    if annotated:
        lines = ["Fileteado scroll accent - print at 75% = 9 x 3 cm",
                 "(SPEC motif 8-10 cm wide; guide not to scale)",
                 "Scrolls/banner: stem stitch (799 / 823).",
                 "Petals/leaves: satin stitch, two-tone",
                 "(crimson 321, terracotta 921, celeste 799, greens).",
                 "Dots/centre: French knots (972, 310).",
                 "Optional chain stitch on lower banner line.",
                 "Vest back (dresses 2/4) or apron corners."]
        for i, line in enumerate(lines):
            out.append(f'<text x="2" y="{47 + i * 7}" font-size="4.4">{escape(line)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def placement_svg(dress_slug):
    d = DRESSES[dress_slug]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="700" height="920" '
           'viewBox="0 0 700 920" font-family="sans-serif">',
           '<rect width="700" height="920" fill="#fdfdf8"/>',
           f'<text x="30" y="42" font-size="25" font-weight="bold">{escape(d["title"])}</text>',
           '<text x="30" y="68" font-size="15">Motif placement (front view, schematic - not a sewing pattern)</text>',
           # sleeves + bodice + skirt silhouette
           '<path d="M250 130 L150 200 L195 270 L235 240 L235 360 L140 800 L560 800 L465 360 '
           'L465 240 L505 270 L550 200 L450 130 Q350 175 250 130 Z" fill="#f4ead8" '
           'stroke="#555555" stroke-width="2.5"/>',
           '<path d="M235 360 L465 360" stroke="#555555" stroke-width="1.5" stroke-dasharray="6 4"/>',
           '<text x="350" y="352" font-size="13" text-anchor="middle">waist</text>']
    for slug, label, x, y, w, h in d["boxes"]:
        if slug == "fileteado-scroll-accent":
            size = "9 x 3 cm (print transfer at 75%)"
        else:
            st = stats(MOTIFS[slug]["matrix"])
            size = f'{cm(st["w"]):.1f} x {cm(st["h"]):.1f} cm at 14ct'
            if "repeat_step" in MOTIFS[slug]:
                size = "band 5.4 cm deep (2x2 blocks), repeat 8.7 cm"
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#b7d3ea" '
                   f'fill-opacity="0.55" stroke="#2f5aa8" stroke-width="2" stroke-dasharray="7 4"/>')
        fs = min(14, (w - 8) / max(len(label), 1) / 0.58)
        out.append(f'<text x="{x + w / 2}" y="{y + h / 2 - 4}" font-size="{fs:.1f}" font-weight="bold" '
                   f'text-anchor="middle">{escape(label)}</text>')
        out.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 16}" font-size="12" '
                   f'text-anchor="middle">{size}</text>')
    ny = 845
    for note in d["notes"]:
        out.append(f'<text x="30" y="{ny}" font-size="15">{escape(note)}</text>')
        ny += 24
    out.append("</svg>")
    return "\n".join(out) + "\n"


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def main():
    written = []
    for dress_slug, d in DRESSES.items():
        folder = os.path.join(BASE, dress_slug)
        for slug in d["motifs"]:
            if slug == "fileteado-scroll-accent":
                written.append(write(os.path.join(folder, slug + "-transfer.svg"), fileteado_svg()))
                written.append(write(os.path.join(folder, slug + "-chart.svg"), fileteado_svg(annotated=True)))
                continue
            written.append(write(os.path.join(folder, slug + "-chart.svg"), chart_svg(slug)))
            if MOTIFS[slug]["transfer"]:
                written.append(write(os.path.join(folder, slug + "-transfer.svg"), transfer_svg(slug)))
        written.append(write(os.path.join(folder, "placement.svg"), placement_svg(dress_slug)))
    written.append(write(os.path.join(BASE, "VERIFICATION.md"), verification(written)))
    written.append(write(os.path.join(BASE, "README.md"), readme()))
    for p in written:
        print(os.path.relpath(p, BASE))


def verification(written):
    lines = ["# Verification", "",
             "Generated by `generate_charts.py` (rerun it to reproduce every number below).", "",
             "## Motif dimensions and stitch counts (14ct Aida / 28ct linen over 2)", "",
             "| Motif | Grid (sts) | Finished size (cm) | Stitches | Colours |",
             "|---|---|---|---|---|"]
    checks = []
    for slug, m in MOTIFS.items():
        rows, st = MATRICES[m["matrix"]], stats(m["matrix"])
        lines.append(f'| {slug} | {st["w"]} x {st["h"]} | {cm(st["w"]):.2f} x {cm(st["h"]):.2f} '
                     f'| {st["total"]} | {len(st["counts"])} |')
        checks.append((f"{slug}: grid rectangular ({st['w']} wide on every row)",
                       all(len(r) == st["w"] for r in rows)))
        checks.append((f"{slug}: every symbol in palette",
                       set("".join(rows)) - {"."} <= set(PALETTE)))
        # recompute cm independently: 14 sts/inch, 2.54 cm/inch
        checks.append((f"{slug}: stated cm = stitches/14*2.54",
                       abs(cm(st["w"]) - st["w"] / 14 * 2.54) < 1e-9))
        shape_asym = sum(1 for r in rows for i, ch in enumerate(r)
                         if (ch == ".") != (r[-1 - i] == "."))
        checks.append((f"{slug}: stitched shape left-right symmetric (0 asymmetric cells)",
                       shape_asym == 0))
    for slug in ("polish-floral-sprig", "polish-floral-sprig-small",
                 "guarda-pampa-band", "guarda-pampa-band-variant"):
        rows = MATRICES[MOTIFS[slug]["matrix"]]
        checks.append((f"{slug}: fully symmetric incl. colour",
                       all(r == r[::-1] for r in rows)))
    lines += ["", "## Guarda pampa tiling", ""]
    for slug in ("guarda-pampa-band", "guarda-pampa-band-variant"):
        rows = MATRICES[MOTIFS[slug]["matrix"]]
        edge_match = all(r[0] == r[-1] for r in rows)
        # tile 3 repeats overlapping the shared edge column; check no conflicts
        step = MOTIFS[slug]["repeat_step"]
        tiled = []
        conflict = False
        for r in rows:
            row = list(r)
            for k in range(1, 3):
                for i, ch in enumerate(r):
                    pos = k * step + i
                    if pos < len(row):
                        conflict |= row[pos] != ch
                    else:
                        row.append(ch)
            tiled.append("".join(row))
        checks.append((f"{slug}: first and last columns identical (shared tile edge)", edge_match))
        checks.append((f"{slug}: 3 repeats tile with no overlap conflicts "
                       f"(tiled width {len(tiled[0])} sts = {cm(len(tiled[0])):.2f} cm)", not conflict))
        lines.append(f"- {slug}: chart {len(rows[0])} sts wide, repeat step {step} sts "
                     f"({cm(step):.2f} cm at 14ct), band {len(rows)} sts deep "
                     f"({cm(len(rows)):.2f} cm). Edge columns identical: {edge_match}. "
                     f"Example tiled sash front of 10 repeats = {10 * step + 1} sts "
                     f"= {cm(10 * step + 1):.1f} cm.")
    # SVG well-formedness + stitch-block counts in charts
    lines += ["", "## Generated files", ""]
    for p in written:
        rel = os.path.relpath(p, BASE)
        if p.endswith(".svg"):
            root = ET.parse(p).getroot()
            blocks = sum(1 for e in root.iter() if e.get("class") == "stitch")
            lines.append(f"- `{rel}` - valid XML" + (f", {blocks} stitch blocks" if blocks else ""))
            if "-chart.svg" in rel and "fileteado" not in rel:
                slug = os.path.basename(p).replace("-chart.svg", "")
                checks.append((f"{rel}: stitch blocks = grid stitch count",
                               blocks == stats(MOTIFS[slug]["matrix"])["total"]))
    lines += ["", "## Checks", ""]
    for name, ok in checks:
        lines.append(f"- [{'PASS' if ok else 'FAIL'}] {name}")
    lines += ["", f"**{sum(ok for _, ok in checks)}/{len(checks)} checks passed.**", ""]
    assert all(ok for _, ok in checks), "verification failed"
    return "\n".join(lines)


def readme():
    lines = ["# Embroidery charts - multicultural dresses (5T / 110 cm, age 4)", "",
             "Aligned to designs/SPEC.md (5T/110 cm primary, age 4; palette hexes in the charts).",
             "Counted cross-stitch charts (colour blocks + symbols, grid lines every stitch,",
             "bold every 10) plus true-size line-art transfer outlines for free embroidery.",
             "Regenerate everything with `python3 generate_charts.py` (stdlib only).",
             "Base fabric: **14-count Aida**, or 28-count evenweave linen over 2 threads",
             "(identical finished size). 2 strands of DMC stranded cotton for cross stitch.",
             "Charts are not to scale; `-transfer.svg` files are true size printed at 100%.", "",
             "## Index by dress", ""]
    for dress_slug, d in DRESSES.items():
        lines.append(f"### {d['title']} (`{dress_slug}/`)")
        lines.append(f"- `placement.svg` - where each motif sits, with finished sizes")
        for slug in d["motifs"]:
            if slug == "fileteado-scroll-accent":
                lines.append(f"- `{slug}-chart.svg` - annotated guide (12 x 4 cm motif); "
                             f"`{slug}-transfer.svg` - true-size outline, mirror for second sash end")
                continue
            m = MOTIFS[slug]; st = stats(m["matrix"])
            extra = (f"; tileable, {m['repeat_step']}-square repeat, worked in 2x2 blocks "
                     f"= 5.4 cm deep x 8.7 cm repeat (SPEC band)" if "repeat_step" in m else "")
            tr = f"; `{slug}-transfer.svg` true-size outline" if m["transfer"] else ""
            lines.append(f"- `{slug}-chart.svg` - {m['title']}; {m['placement']}; "
                         f"{st['w']} x {st['h']} sts = {cm(st['w']):.1f} x {cm(st['h']):.1f} cm at 14ct, "
                         f"{st['total']} stitches{extra}{tr}")
        lines.append("")
    lines += ["## Materials", "",
              "- 14ct Aida (white/cream) for apron/vest panels, or waste canvas / water-soluble",
              "  canvas basted onto the garment fabric for counted work directly on a blouse/sash.",
              "- 28ct evenweave linen if a softer ground is wanted (stitch over 2 threads).",
              "- Matte organic cotton embroidery floss (SPEC: organic fibres only; DMC codes below",
              "  are the colour reference - match SPEC hexes under daylight), tapestry needle 24,",
              "- Soft cotton voile to back all embroidery so no knots touch skin (SPEC).",
              "  small hoop or frame, sharp embroidery scissors, fabric marker / chalk.",
              "- For free embroidery: crewel needle size 7-9, water-soluble stabiliser or",
              "  tracing paper, lightbox or window for transfer.",
              "- One skein of each colour is ample per dress at this size; buy 2 of crimson 321",
              "  and leaf green 702 if working several dresses (dye-lot safety).", "",
              "## Stitch and colour legend", "",
              "| Symbol | DMC | Colour | Used as |", "|---|---|---|---|"]
    used = {"W": "highlights, guarda ground stripes", "c": "celeste ground / pale shading",
            "C": "celeste, cornflower shading", "B": "cornflower petals", "N": "navy outlines/diamonds",
            "R": "poppy / crimson petals", "M": "magenta petals and buds", "P": "petal shading",
            "Y": "marigold petals, centres", "O": "orange shading", "G": "leaves and stems",
            "g": "leaf shading", "S": "wheat ears", "K": "flower centres, black guarda"}
    for ch, (name, dmc, hexcol, sym) in PALETTE.items():
        lines.append(f"| {sym} | {dmc} | {name} | {used[ch]} |")
    lines += ["## Scaling for 5T / 7T / 12T (SPEC grading: motif +15% at 7T, +35% at 12T)", "",
              "Base charts are 5T. Scale by fabric count and/or print percentage for transfers:",
              "7T = 115% (about 12ct instead of 14ct), 12T = 135% (about 10-11ct).",
              "Guarda band depth/width grade the same way; ribbon/band widths +0.5 cm at 12T only.", "",
              "| Motif | 5T (14ct) | 7T (+15%) | 12T (+35%) |", "|---|---|---|---|"]
    for slug, m in MOTIFS.items():
        st = stats(m["matrix"])
        lines.append(f"| {slug} | {cm(st['w']):.1f} x {cm(st['h']):.1f} cm "
                     f"| {cm(st['w']) * 1.15:.1f} x {cm(st['h']) * 1.15:.1f} cm "
                     f"| {cm(st['w']) * 1.35:.1f} x {cm(st['h']) * 1.35:.1f} cm |")
    lines += ["",
              "- Guarda worked in 2x2 blocks: 5.4 cm deep / 8.7 cm repeat at 5T;",
              "  6.2 / 10.0 cm at 7T and 7.3 / 11.7 cm at 12T if scaled fully - or keep the",
              "  5T block size and add repeats for the longer sash/hem (SPEC band 5-6 cm).",
              "- Guarda repeats needed: sash/hem length in cm / repeat width, rounded up,",
              "  then centre a diamond on the garment centre front and trim ends symmetrically.",
              "- Transfer outlines: print at 100% (5T), 115% (7T) or 135% (12T);",
              "  fileteado print at 75% / 86% / 101% for the SPEC 8-10 cm motif width.", "",
              "## Care", "",
              "- Test crimson/magenta skeins for colourfastness on a scrap before first wash;",
              "  wash the finished dress cool (30 C), inside out, mild detergent, no bleach.",
              "- Press from the reverse over a towel so the stitches keep their relief;",
              "  never iron directly on French knots or satin stitch.",
              "- Store flat or hanging, away from prolonged sunlight (reds fade first).", "",
              "## Notes and rough spots", "",
              "- `designs/SPEC.md` appeared during this work; palette, placements, guarda depth",
              "  and grading above follow it. One divergence to decide: the brief asked for a",
              "  Polish poppy/cornflower/wheat sprig, while SPEC grammar specifies a layered",
              "  Polish rose (4-5 cm) with white/cream filler flowers. The sprig chart follows",
              "  the brief; recolouring cornflowers cream/crimson would move it toward SPEC.",
              "- Floral petals are deliberately solid folk blocks (china poblana / Polish style),",
              "  not shaded botanical work; the pale-pink inner petal gives the only modelling.",
              "- White stitches (B5200) on white ground read by texture only - use cream Aida or",
              "  a coloured sash so the guarda white stripes show.",
              "- DMC hex values in the SVGs are screen approximations; match thread by code.",
              "- The fileteado accent is free embroidery only (no counted grid) by design;",
              "  its outline is drawn 12 cm wide - print at 75% for the SPEC 9 cm motif.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
