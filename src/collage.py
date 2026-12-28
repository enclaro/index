# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "Pillow>=10"]
# ///
"""Print the En Claro landscape as four transparent plates. No network inputs."""

from pathlib import Path
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / "assets"
print_source = Image.open(ASSETS / "andes.webp").convert("RGB")
S = 2
W, H = 1280, 354
size = (W * S, H * S)
rng = np.random.default_rng(1357)
r = random.Random(435)
paper = "#fffdf4"


def sheet():
    return Image.new("RGBA", size)


def pts(seq):
    return [(round(x * S), round(y * S)) for x, y in seq]


def rough(points, k=1):
    """Fibres, tears and wider breaks along the contour of a cutout."""
    p = []
    for (x, y), (a, b) in zip(points, points[1:] + points[:1]):
        length = max(0.5, math.hypot(a - x, b - y))
        n = max(1, round(S * length))
        t = np.arange(n)
        offsets = rng.normal(0, 0.72, n)
        for step, sd in [(5, 0.6), (16, 0.87), (48, 1.4), (138, 2.2)]:
            grid = np.arange(0, n + step, step)
            offsets += np.interp(t, grid, rng.normal(0, sd, len(grid)))
        offsets *= k / length
        p.extend(
            zip(
                x + (a - x) * t / n - (b - y) * offsets,
                y + (b - y) * t / n + (a - x) * offsets,
            )
        )
    return pts(p)


def mask(p, k=1):
    m = Image.new("L", size)
    ImageDraw.Draw(m).polygon(rough(p, k), fill=255)
    return m


def line(dst, p, c, w=0.5):
    ImageDraw.Draw(dst).line(pts(p), fill=c, width=max(1, round(S * w)))


def lay(dst, fill, m, rim=0, shade=0):
    layer = (
        Image.new("RGBA", size, fill) if isinstance(fill, str) else fill.convert("RGBA")
    )
    layer.putalpha(m)
    if rim:
        border = m.filter(ImageFilter.MaxFilter(round(S * rim) * 2 + 1))
        backing = Image.new("RGBA", size, paper)
        backing.putalpha(border)
        backing.alpha_composite(layer)
        layer = backing
    if shade:
        shadow = Image.new("RGBA", size, "#162f4c")
        shadow.putalpha(
            layer.getchannel("A")
            .filter(ImageFilter.GaussianBlur(shade * S))
            .point(lambda v: v * 0.33)
        )
        dst.alpha_composite(shadow, (S, round(shade * S)))
    dst.alpha_composite(layer)


def save(im, name, grain=7):
    data = np.asarray(im).copy()
    fibres = rng.normal(0, grain, (H * S, W * S, 1)) + rng.normal(0, 2, (H * S, 1, 1))
    data[:, :, :3] = np.clip(data[:, :, :3].astype("f") + fibres, 0, 255)
    assert not (
        data[0, :, 3].any()
        or data[-1, :, 3].any()
        or data[:, 0, 3].any()
        or data[:, -1, 3].any()
    ), name
    Image.fromarray(data).save(ASSETS / (name + ".webp"), quality=88, method=5)


# Thin scraps of torn blue stock, kept clear of the headline.
sky = sheet()
for flip in (False, True):

    def mirror(p):
        return [(W - x, y + 11) for x, y in p] if flip else p

    lay(
        sky,
        "#dae9ed",
        mask(
            mirror(
                [
                    (69, 206),
                    (106, 122),
                    (210, 99),
                    (314, 65),
                    (419, 93),
                    (490, 126),
                    (623, 159),
                    (569, 228),
                    (234, 260),
                ]
            ),
            1.7,
        ),
    )
    lay(
        sky,
        "#9acbe6",
        mask(
            mirror(
                [
                    (73, 210),
                    (120, 138),
                    (232, 102),
                    (342, 111),
                    (387, 93),
                    (465, 127),
                    (639, 168),
                    (618, 222),
                    (117, 249),
                ]
            ),
            1.45,
        ),
    )
    lay(
        sky,
        "#d4e8ef",
        mask(
            mirror(
                [
                    (162, 185),
                    (333, 124),
                    (372, 141),
                    (462, 139),
                    (622, 170),
                    (639, 220),
                    (211, 219),
                ]
            ),
            1.1,
        ),
    )
    # Printed half-tone tint.
    draw = ImageDraw.Draw(sky)
    for i in range(112):
        for j in range(31):
            x = 103 + i * 3.8
            y = 63 + j * 3.8 + x * 0.10
            a = 1 - ((x - 327) / 208) ** 2 - ((y - 123) / 46) ** 2
            if a < 0.04:
                continue
            if flip:
                x, y = W - x, y + 13
            rad = 0.7 * a
            draw.ellipse(pts([(x - rad, y - rad), (x + rad, y + rad)]), fill="#71abc8")
    for j in range(74):
        x = r.gauss(410, 47)
        y = r.gauss(135, 4) + 0.07 * (x - 406)
        line(
            sky,
            mirror([(x, y), (x + 12 + 48 * r.random(), y - 0.65)]),
            r.choice([paper, "#f4f1e9", "#e1eef1"]),
            r.uniform(0.4, 1.4),
        )
save(sky, "cielo")

# The sun is an independent gilded disc, not a crop from the old horizon.
sun = sheet()
cx, cy = 640, 211
for i in range(121):
    a = math.pi * i / 120
    co, si = math.cos(a), math.sin(a)

    def ray(d, t):
        return cx + d * co + t * si, cy - d * si + t * co

    length = [181, 117, 139, 109][i % 4] + r.uniform(-7, 7)
    weight = 3.25 if not i % 4 else 0.94
    ImageDraw.Draw(sun).polygon(
        pts([ray(68, weight), ray(length, 0), ray(68, -weight)]),
        fill=("#e5a032" if i % 4 == 0 else "#eeba58"),
    )
for radius, c in [(83, paper), (79, "#d59623"), (78, "#ffedbb"), (74, "#f9c347")]:
    ImageDraw.Draw(sun).ellipse(
        pts([(cx - radius, cy - radius), (cx + radius, cy + radius)]), fill=c
    )
for u in np.arange(-73, 74, 1.5):
    length = math.sqrt(74**2 - u * u)
    line(
        sun,
        [(cx - length, cy + u), (cx + length, cy + u)],
        "#e79a26" if u > 16 else "#fed87d",
    )
save(sun, "sol", 6)

# Map the original Andean engraving into a sequence of paper silhouettes.
# No external pictures or city elements are used.
land = sheet()


def cut_ridge(p, base, light, dark, roughness, outline, depth, texture=False):
    """Score and fold the mountain face, with a second engraved ink pass."""
    m = mask(p + base, roughness)
    panel = Image.new("RGB", size, light)
    if texture:
        # Stretch the two real snowfields of the original print over the cutout.
        for right in (False, True):
            x0, x1 = (0, 640) if not right else (640, 1280)
            px = np.arange(x0 * S, x1 * S) / S
            levels = np.interp(px, *zip(*p))
            tx = np.interp(
                px,
                [
                    0,
                    90,
                    150,
                    196,
                    243,
                    289,
                    364,
                    447,
                    580,
                    640,
                    718,
                    795,
                    878,
                    947,
                    1011,
                    1058,
                    1116,
                    1205,
                    1280,
                ],
                [
                    0,
                    48,
                    94,
                    120,
                    147,
                    197,
                    267,
                    351,
                    504,
                    566,
                    785,
                    849,
                    936,
                    997,
                    1095,
                    1120,
                    1156,
                    1248,
                    1278,
                ],
            )
            original = np.interp(
                tx,
                [
                    0,
                    50,
                    95,
                    117,
                    147,
                    161,
                    175,
                    196,
                    245,
                    266,
                    306,
                    339,
                    359,
                    402,
                    457,
                    521,
                    605,
                    681,
                    775,
                    805,
                    845,
                    873,
                    933,
                    968,
                    997,
                    1020,
                    1095,
                    1104,
                    1120,
                    1145,
                    1155,
                    1181,
                    1250,
                    1280,
                ],
                [
                    176,
                    181,
                    136,
                    160,
                    128,
                    141,
                    168,
                    161,
                    221,
                    202,
                    225,
                    263,
                    248,
                    282,
                    266,
                    289,
                    319,
                    321,
                    282,
                    286,
                    255,
                    267,
                    218,
                    228,
                    196,
                    202,
                    142,
                    163,
                    129,
                    178,
                    158,
                    191,
                    144,
                    145,
                ],
            )
            v = (np.arange(H * S)[:, None] / S - levels) / np.maximum(14, 252 - levels)
            ty = original + 4 + v * (309 - original)
            sample = np.asarray(print_source)[
                np.clip((ty * S).astype(int), 0, 799),
                np.clip((tx * S).astype(int), 0, 2559),
            ]
            tint = ImageOps.colorize(
                Image.fromarray(sample).convert("L"),
                dark,
                paper,
                mid=light,
                blackpoint=48,
                whitepoint=240,
                midpoint=174,
            )
            panel.paste(tint, (x0 * S, 0))
    d = ImageDraw.Draw(panel, "RGBA")
    for (x1, y1), (x2, y2) in zip(p, p[1:]):
        descending = y2 > y1
        apex = (x1, y1) if descending else (x2, y2)
        h = max(12, 252 - apex[1])
        drift = h * (0.12 + (0.22 if descending else -0.36))
        if texture:
            d.polygon(
                pts(
                    [
                        apex,
                        (x1 + (x2 - x1) * 0.65, y1 + (y2 - y1) * 0.65),
                        (apex[0] + drift, apex[1] + h * 0.76),
                    ]
                ),
                fill="#173e683c" if descending else "#fffef480",
            )
        for _ in range(int(3.7 * (x2 - x1))):
            u = r.random()
            x = x1 + u * (x2 - x1)
            y = y1 + u * (y2 - y1)
            dy = r.uniform(0.08, 0.96) * h
            dx = (0.24 if descending else -0.45) * dy + r.gauss(0, 1.4)
            c = (
                (7, 36, 69, r.randint(20, 95))
                if descending
                else (255, 254, 242, r.randint(24, 92))
            )
            d.line(
                pts(
                    [
                        (x, y),
                        (x + dx * 0.43 + r.uniform(-2, 2), y + dy * 0.45),
                        (x + dx, y + dy),
                    ]
                ),
                fill=c,
                width=1,
            )
    lay(land, panel, m, outline, depth)


cut_ridge(
    [
        (130, 191),
        (307, 141),
        (398, 152),
        (420, 130),
        (462, 171),
        (498, 161),
        (518, 188),
        (539, 180),
        (567, 216),
        (601, 218),
        (637, 247),
        (684, 219),
        (715, 222),
        (768, 173),
        (798, 187),
        (850, 139),
        (892, 171),
        (973, 133),
        (1156, 199),
    ],
    [(1110, 252), (146, 254)],
    "#b1cddc",
    "#547792",
    1.25,
    2,
    3,
)
cut_ridge(
    [
        (52, 212),
        (92, 169),
        (117, 172),
        (151, 111),
        (172, 127),
        (196, 101),
        (204, 115),
        (243, 45),
        (269, 89),
        (280, 115),
        (291, 104),
        (324, 163),
        (355, 136),
        (375, 154),
        (386, 151),
        (423, 195),
        (451, 170),
        (477, 195),
        (495, 196),
        (549, 230),
        (575, 227),
        (613, 253),
        (653, 244),
        (679, 237),
        (695, 240),
        (722, 222),
        (745, 225),
        (767, 196),
        (797, 186),
        (815, 190),
        (847, 163),
        (878, 129),
        (899, 160),
        (922, 151),
        (949, 115),
        (963, 126),
        (1010, 76),
        (1027, 89),
        (1058, 35),
        (1082, 82),
        (1096, 109),
        (1114, 89),
        (1132, 137),
        (1151, 126),
        (1202, 191),
        (1233, 209),
    ],
    [(1178, 263), (104, 269)],
    "#85acc6",
    "#123f6c",
    0.95,
    3.5,
    4,
    True,
)
cut_ridge(
    [
        (51, 230),
        (129, 158),
        (164, 188),
        (200, 162),
        (229, 176),
        (265, 149),
        (332, 196),
        (350, 188),
        (389, 223),
        (426, 211),
        (469, 236),
        (493, 230),
        (545, 252),
        (724, 256),
        (804, 218),
        (835, 217),
        (866, 193),
        (916, 210),
        (974, 166),
        (1007, 173),
        (1043, 137),
        (1073, 158),
        (1100, 147),
        (1163, 185),
        (1207, 190),
        (1230, 227),
    ],
    [(1168, 271), (110, 276)],
    "#457ea6",
    "#153b63",
    1.1,
    2,
    3,
)
save(land, "montanas", 7)

# Water is built from narrow translucent strips of blue stock over the foothills.
water = sheet()
for j, (t, b, c) in enumerate(
    [(245, 292, "#b3d6df"), (269, 309, "#7eb4d2"), (292, 331, "#9dc6d6")]
):
    x0 = 125 + j * 97
    x1 = 1142 - j * 88
    lay(
        water,
        c,
        mask(
            [
                (x0, t + r.uniform(-4, 5)),
                (519, t),
                (742, t - 1),
                (x1, t + 3),
                (x1 - 60, b - 9),
                (790, b - 3),
                (620, b),
                (405, b - 6),
                (x0 + 55, b - 11),
            ],
            0.53,
        ),
        1.3,
        2,
    )
for j in range(3800):
    y = r.uniform(246, 331)
    t = (y - 246) / 85
    x = r.uniform(158 + t * 221, 1100 - t * 218)
    w = r.uniform(1, 21 + 30 * t)
    c = r.choice(
        [
            "#f8f7e8",
            "#edf1e5",
            "#3a709b",
            "#4488a7",
            "#fffbec",
            "#8bbacf",
            "#f2f3ed",
            "#fbf9ed",
        ]
    )
    line(
        water,
        [(x - w / 2, y), (x + w / 2, y + r.uniform(-0.7, 0.7))],
        c,
        r.uniform(0.3, 1.5),
    )
for j in range(990):
    y = r.uniform(245, 327)
    t = (y - 245) / 82
    x = r.gauss(640, 9 + t * 25)
    w = r.uniform(1, 18 + 31 * t)
    c = r.choice(["#fff6cb", "#efb445", "#fffef1", "#ffdc7b", "#fffceb"])
    line(
        water,
        [(x - w / 2, y), (x + w / 2, y + r.uniform(-0.55, 0.55))],
        c,
        r.uniform(0.5, 1.7),
    )
for flip in [False, True]:
    for i, (c, p) in enumerate(
        [
            (
                "#1e5681",
                [
                    (46, 227),
                    (122, 201),
                    (162, 207),
                    (207, 183),
                    (242, 206),
                    (289, 207),
                    (346, 238),
                    (383, 230),
                    (430, 251),
                    (494, 260),
                    (330, 267),
                    (151, 279),
                    (70, 268),
                ],
            ),
            (
                "#103759",
                [
                    (68, 257),
                    (116, 227),
                    (159, 223),
                    (222, 254),
                    (256, 252),
                    (321, 276),
                    (385, 281),
                    (208, 290),
                    (137, 285),
                ],
            ),
        ]
    ):
        if flip:
            p = [(W - x, y - 6 + 4 * math.sin(x / 40)) for x, y in p]
        m = mask(p, 1.15)
        stock = Image.new("RGBA", size, c)
        for j in range(2600):
            x = r.uniform(50, 489)
            y = r.uniform(178, 284)
            a = W - x if flip else x
            line(
                stock,
                [(a, y), (a + 1.6, y + r.random() * 9)],
                r.choice(["#0c314e", "#42759a", "#698cab", "#1b4c72"]),
                0.5,
            )
        lay(water, stock, m, 1.8, 3.2)
    for j in range(295):
        x = r.uniform(117, 417)
        y = 282 + 0.056 * (x - 171) + r.gauss(0, 5)
        a = W - x if flip else x
        line(
            water,
            [(a, y), (a + r.uniform(4, 39), y - 0.35)],
            r.choice(["#234e76", "#5792b2", "#e4eced", "#b4ccda"]),
            r.uniform(0.35, 1),
        )
save(water, "agua", 6)
