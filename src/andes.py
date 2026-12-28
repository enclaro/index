# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow", "numpy"]
# ///
"""A two-ink postcard of the Andes. Optional; the rendered print ships with the site."""

from pathlib import Path
from PIL import Image, ImageDraw
import random, math
import numpy as np

random.seed(689)
r = random.random
rng = np.random.default_rng(890)
S = 3
W = 1280
H = 400
x = np.arange(W * S) / S
y = np.arange(H * S) / S


def rgb(c):
    return np.array(list(bytes.fromhex(c)), dtype=float)


def mix(a, b, f):
    return np.asarray(a) + (np.asarray(b) - a) * np.array(f)[..., None]


def raster(arr):
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)))


def gradient(t, stops):
    return np.stack(
        [
            np.interp(t, [s[0] for s in stops], [rgb(s[1])[i] for s in stops])
            for i in range(3)
        ],
        axis=-1,
    )


def noise(n, periods):
    a = np.arange(n)
    v = np.zeros(n)
    for p, k in periods:
        xx = np.arange(0, n + p * S, p * S)
        v += np.interp(a, xx, rng.normal(0, k, len(xx)))
    return v


sky = gradient(
    y,
    [
        (0, "cbe4f3"),
        (150, "e0edf0"),
        (260, "f9f4e4"),
        (310, "ffedc7"),
        (315, "fdf0d8"),
        (316, "b9d4de"),
        (342, "e9ecdf"),
        (400, "74abca"),
    ],
)
base = mix(
    sky[:, None],
    rgb("fff9e9"),
    (0.48 * np.exp(-(((x - 640) / 470) ** 2)))[None, :]
    * np.clip((327 - y[:, None]) / 45, 0, 1),
)
im = raster(base)
del base
d = ImageDraw.Draw(im, "RGBA")


def pt(pts):
    return [(round(a * S), round(b * S)) for a, b in pts]


def line(pts, c, w=0.42):
    d.line(pt(pts), c, width=max(1, round(w * S)))


def shape(pts, c):
    d.polygon(pt(pts), fill=c)


def dot(a, b, r, c):
    d.ellipse(((a - r) * S, (b - r) * S, (a + r) * S, (b + r) * S), fill=c)


# wind-swept cloud banks
for cx, cy, width, h in [
    (64, 105, 207, 19),
    (255, 169, 160, 14),
    (1240, 98, 190, 21),
    (954, 194, 98, 9),
    (1083, 149, 156, 11),
    (82, 211, 202, 12),
    (430, 236, 120, 7),
    (900, 245, 110, 7),
]:
    for j in range(110):
        a = random.gauss(cx, width * 0.42)
        b = cy - r() ** 2 * h * math.exp(-(((a - cx) / (0.55 * width)) ** 2)) + r() * 3
        length = width * (0.04 + r() ** 2 * 0.48)
        d.ellipse(
            (
                (a - length * 0.6) * S,
                (b - r() * h * 0.44) * S,
                (a + length * 0.6) * S,
                (b + r() * 3) * S,
            ),
            fill=(255, 251, 239, random.randint(11, 62)),
        )
    for _ in range(40):
        a = random.gauss(cx, width * 0.45)
        b = cy + random.gauss(2, 3)
        line([(a, b), (a + r() * 65, b - 0.6)], (255, 254, 246, 110))
# solar engraving
for n in range(112):
    t = math.pi * n / 112
    ca, sa = math.cos(t), math.sin(t)
    L = (51 if n % 2 else 73) + r() * 12
    shape(
        [
            (640 + ca * 29 - sa * 0.9, 306 - sa * 29 - ca * 0.9),
            (640 + ca * L, 306 - sa * L),
            (640 + ca * 29 + sa * 0.9, 306 - sa * 29 + ca * 0.9),
        ],
        (231, 167, 51, 85 if n % 2 else 125),
    )
dot(640, 306, 38, "#fff4cd")
dot(640, 306, 35, "#f4bb4f")
dot(640, 306, 33, "#ffd26b")
for n in range(42):
    b = n * 0.82
    w = math.sqrt(33**2 - (b - 1) ** 2)
    line([(640 - w, 306 - b), (640 + w, 306 - b)], (228, 142, 36, 110))
# water, ripples and sun path
d.rectangle([0, 316 * S, W * S, H * S], fill=(199, 223, 231, 68))
for j in range(5400):
    a = r() * W
    b = 316 + r() * (H - 316)
    length = (r() ** 2 * 40 + 1) * (b - 260) / 90
    line(
        [(a, b), (a + length, b + r() * 0.9 - 0.45)],
        random.choice(
            [
                (52, 114, 148, 75),
                (255, 252, 236, 210),
                (81, 135, 161, 100),
                (246, 245, 218, 190),
            ]
        ),
        0.25 + r() * 0.55,
    )
for _ in range(520):
    b = 316 + r() * 83
    a = random.gauss(640, 14 + (b - 316) * 0.45)
    k = r() * 17
    line(
        [(a - k, b), (a + k, b)],
        random.choice(
            [(255, 226, 148, 155), (255, 253, 233, 244), (255, 245, 207, 210)]
        ),
        0.5 + r(),
    )


# Successive darker plates. Each ridge is cut from a rough profile, with vertical lithographic scree and snow.
def ridge(points, bottom, light, dark, strength, snow=False, trees=0):
    global d, im
    surf = np.interp(x, *zip(*points)) + noise(
        len(x),
        [
            (19, 3.6 * strength),
            (6, 2.5 * strength),
            (2, 1.25 * strength),
            (0.65, 0.48 * strength),
        ],
    )
    visible = np.minimum(surf, bottom)
    col = rgb(dark)
    shape([(0, bottom)] + list(zip(x, visible)) + [(W, bottom)], "#" + light)
    slopes = (np.roll(surf, -9) - np.roll(surf, 9)) / 6
    for i in range(0, len(x), 2):
        a = x[i]
        b = visible[i]
        h = bottom - b
        if h < 1 or (trees and h < 4):
            continue
        v = slopes[i]
        sign = 1 if v > 0 else -1
        depth = h * (0.14 + 0.88 * r())
        dx = sign * depth * (0.28 + 0.6 * r())
        cc = tuple(map(int, col))
        if snow and b < 281:
            length = min(h, (283 - b) * (0.15 + r() * 0.68))
            w = length * (0.26 + r() * 0.34)
            shape(
                [
                    (a, b),
                    (a + sign * w * 0.65, b + length * 0.55),
                    (a + sign * w, b + length),
                    (a + sign * w * 0.3 - 1, b + length * 0.48),
                ],
                (255, 255, 247, random.randint(110, 244)),
            )
        alpha = int((37 + min(1, abs(v)) * 60 + r() * 70) * (0.36 if v < 0 else 1))
        if snow and v > 0 and r() < 0.36:
            shape(
                [
                    (a, b),
                    (a + dx * 0.27, b + depth * 0.4),
                    (a + dx, b + depth),
                    (a + dx * 0.2 - 4, b + depth * 0.4),
                ],
                (*cc, alpha),
            )
        m = 0 if not snow or v > 0 else r() * 0.72
        line(
            [
                (a + dx * m, b + depth * m),
                (a + dx * (m + 0.18), b + depth * (m + 0.18)),
                (a + dx, b + depth),
            ],
            (*cc, alpha),
            r() * 0.8 + 0.25,
        )
        if trees:
            z = trees * (r() ** 3 + 0.14)
            shape([(a - 1, b + 1), (a + 0.08, b - z), (a + 1, b + 2)], (*cc, 116))
    line(list(zip(x, visible)), (*map(int, col), 130), 0.5)
    for j in range(1300):
        i = int(r() * len(x))
        a = x[i]
        b = visible[i]
        h = bottom - b
        if h < 3:
            continue
        yy = b + r() * h
        L = min(h * 0.3, r() * 9)
        line([(a, yy), (a + L, yy - 0.38)], (*map(int, col), random.randint(23, 79)))
    for i in range(0, len(x), 6):
        if visible[i] < bottom - 1:
            a = x[i]
            b = bottom + r() * min(38, (bottom - visible[i]) * 0.22)
            line([(a - 2, b), (a + 12 * r(), b)], (*map(int, col), 48), 0.6)


ridge(
    [
        (0, 193),
        (205, 217),
        (303, 246),
        (366, 226),
        (403, 252),
        (435, 240),
        (485, 265),
        (510, 253),
        (565, 282),
        (600, 298),
        (626, 308),
        (675, 304),
        (720, 285),
        (822, 235),
        (841, 245),
        (897, 227),
        (991, 256),
        (1200, 192),
        (1280, 230),
    ],
    316,
    "c4d6dc",
    "769eb9",
    0.75,
    True,
)
ridge(
    [
        (0, 176),
        (50, 181),
        (95, 136),
        (117, 160),
        (147, 128),
        (161, 141),
        (175, 168),
        (196, 161),
        (245, 221),
        (266, 202),
        (306, 225),
        (339, 263),
        (359, 248),
        (402, 282),
        (457, 266),
        (521, 289),
        (605, 319),
        (681, 321),
        (775, 282),
        (805, 286),
        (845, 255),
        (873, 267),
        (933, 218),
        (968, 228),
        (997, 196),
        (1020, 202),
        (1095, 142),
        (1104, 163),
        (1120, 129),
        (1145, 178),
        (1155, 158),
        (1181, 191),
        (1250, 144),
        (1280, 145),
    ],
    317,
    "9ebed2",
    "3f729a",
    1.35,
    True,
)
ridge(
    [
        (0, 207),
        (114, 236),
        (156, 223),
        (215, 257),
        (286, 265),
        (312, 281),
        (388, 297),
        (474, 313),
        (545, 325),
        (734, 323),
        (832, 301),
        (887, 283),
        (954, 273),
        (1022, 226),
        (1083, 246),
        (1177, 208),
        (1280, 225),
    ],
    321,
    "78a7c2",
    "24537d",
    0.7,
    False,
    2,
)
ridge(
    [
        (0, 229),
        (73, 235),
        (165, 277),
        (239, 298),
        (289, 294),
        (391, 324),
        (429, 332),
        (832, 333),
        (996, 303),
        (1050, 280),
        (1132, 269),
        (1220, 245),
        (1280, 237),
    ],
    332,
    "4b83a4",
    "154568",
    0.55,
    False,
    5,
)
ridge(
    [
        (0, 254),
        (97, 292),
        (138, 296),
        (224, 321),
        (324, 351),
        (959, 353),
        (1046, 322),
        (1081, 321),
        (1165, 288),
        (1280, 285),
    ],
    347,
    "276181",
    "133f60",
    0.53,
    False,
    9,
)
# cypresses
for side in [0, 1]:

    def X(i):
        return W - i if side else i

    for start, end, base, amp, count, ink in [
        (0, 229, 368, 61, 185, "204c68"),
        (0, 171, 401, 96, 88, "103756"),
    ]:
        shape([(X(0), base - 39), (X(end), base + 3), (X(0), base + 9)], "#" + ink)
        for j in range(count):
            a = r() * end
            b = base - 35 * (1 - a / end)
            h = amp * (1 - a / end) ** 0.65 * (0.22 + r() ** 2) + 2
            if j == 0:
                a = 41 if side else 22
                h = 188 if side else 164
            a = X(a)
            c = tuple(map(int, rgb(ink)))
            line([(a, b - h), (a, b + 6)], c, max(0.5, h * 0.012))
            for i in range(int(h * 0.85)):
                t = r()
                yy = b - h + t * h
                l = (t**0.67) * h * (0.035 + 0.114 * r()) * random.choice([-1, 1])
                v = r() * 0.045 * h
                shape(
                    [
                        (a, yy - 0.05 * h),
                        (a + l * 0.65, yy),
                        (a + l, yy - v * 0.35),
                        (a + 0.88 * l, yy + v * 0.5),
                        (a, yy + v),
                    ],
                    (*c, 235),
                )
# fine grain at print size
out = np.asarray(im).astype(np.float32)
out += rng.normal(0, 5.6, (*out.shape[:2], 1)).astype("f")
im = raster(out).resize((W * 2, H * 2), Image.Resampling.LANCZOS)
im.save(Path(__file__).resolve().parents[1] / "assets/andes.webp", quality=89)
