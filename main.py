"""A tiny flour-dusted kitchen robot proudly presents a lopsided sourdough.

Drawn deterministically with Pillow at 2x and downscaled to 1024x1024.
One clear gag: the loaf is wider than the robot, rears up in a huge
bubble on the left, and droops like a tired pancake on the right --
while the baker beams as if it were a trophy.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; all coordinates below are in 1024-space
W = 1024


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


def smooth_closed(points, steps=14):
    """Catmull-Rom spline through points, closed, for organic blobs."""
    out = []
    n = len(points)
    for i in range(n):
        p0, p1 = points[(i - 1) % n], points[i]
        p2, p3 = points[(i + 1) % n], points[(i + 2) % n]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
            ))
    return out


def blob(draw, points, fill, outline=None, width=1):
    poly = smooth_closed(points)
    draw.polygon(pts(poly), fill=fill)
    if outline:
        draw.line(pts(poly + [poly[0]]), fill=outline,
                  width=int(sc(width)), joint="curve")


def ellipse(draw, x0, y0, x1, y1, fill, outline=None, width=1):
    draw.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
                 width=int(sc(width)))


def thick_curve(draw, points, fill, width):
    """A rounded polyline: segments plus a disc at every joint."""
    draw.line(pts(points), fill=fill, width=int(sc(width)), joint="curve")
    r = width / 2
    for x, y in points:
        ellipse(draw, x - r, y - r, x + r, y + r, fill)


def star(draw, cx, cy, r, fill):
    p = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.32
        p.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts(p), fill=fill)


INK = (74, 44, 32, 255)        # warm brown outline, never harsh black
TEAL = (43, 156, 158, 255)
TEAL_D = (27, 110, 116, 255)
CREAM = (255, 243, 222, 255)
CORAL = (238, 104, 84, 255)
GOLD = (246, 183, 74, 255)


def background(img):
    d = ImageDraw.Draw(img, "RGBA")
    top, bot = (255, 233, 199), (255, 205, 155)
    for y in range(W * S):
        t = y / (W * S)
        d.line([(0, y), (W * S, y)],
               fill=tuple(int(top[i] + (bot[i] - top[i]) * t)
                          for i in range(3)) + (255,))
    # spotlight halo so the silhouette pops at thumbnail size
    ellipse(d, 62, 40, 962, 940, (255, 246, 220, 255))
    ellipse(d, 92, 70, 932, 910, None, (244, 190, 120, 160), 5)
    # floor
    d.pieslice(box(-260, 700, 1284, 1250), 0, 180, fill=(232, 150, 104, 255))
    d.arc(box(-260, 700, 1284, 1250), 0, 180, fill=(205, 116, 76, 255),
          width=int(sc(6)))
    ellipse(d, 270, 898, 754, 946, (196, 118, 76, 65))  # ground shadow


def robot_body(img):
    d = ImageDraw.Draw(img, "RGBA")
    # stubby legs, one foot up on tiptoe with effort/pride
    thick_curve(d, [(445, 845), (438, 905)], TEAL_D, 34)
    thick_curve(d, [(585, 845), (612, 892)], TEAL_D, 34)
    ellipse(d, 372, 898, 492, 940, CORAL, INK, 6)          # flat shoe
    ellipse(d, 578, 884, 692, 922, CORAL, INK, 6)          # tiptoe shoe
    ellipse(d, 388, 904, 452, 920, (255, 170, 150, 200))
    # round tin body
    blob(d, [(512, 545), (648, 575), (690, 700), (655, 845),
             (512, 880), (369, 845), (334, 700), (376, 575)],
         TEAL, INK, 7)
    ellipse(d, 392, 600, 470, 800, (120, 205, 200, 130))   # sheen
    # apron, mostly peeking below the loaf, with a heart pocket
    blob(d, [(512, 650), (618, 675), (632, 800), (575, 862),
             (449, 862), (392, 800), (406, 675)],
         (255, 250, 238, 255), (214, 170, 140, 255), 5)
    thick_curve(d, [(430, 665), (512, 700), (594, 665)],
                (238, 150, 140, 255), 10)                  # apron trim
    heart = [(512, 838), (478, 806), (472, 778), (492, 764),
             (512, 780), (532, 764), (552, 778), (546, 806)]
    blob(d, heart, CORAL, (190, 70, 58, 255), 4)
    # flour handprint smudged on the apron
    ellipse(d, 430, 792, 466, 828, (255, 255, 255, 190))
    for dx in (-14, -5, 5, 14):
        ellipse(d, 442 + dx, 772, 454 + dx, 796, (255, 255, 255, 190))
    # arms reaching wide around the loaf (hands drawn over it later)
    for side, hand in ((-1, (238, 706)), (1, (792, 668))):
        path = [(512 + side * 150, 628), (512 + side * 238, 668), hand]
        thick_curve(d, path, INK, 46)
        thick_curve(d, path, TEAL, 34)
        thick_curve(d, [(512 + side * 150, 620),
                        (512 + side * 232, 658)], (120, 205, 200, 160), 10)


def chef_hat(img):
    """Puffy hat on its own layer, tipped the opposite way to the loaf."""
    layer = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    for cx, cy, r in ((420, 238, 78), (512, 196, 96), (604, 238, 78),
                      (466, 262, 72), (560, 262, 72)):
        ellipse(d, cx - r, cy - r, cx + r, cy + r,
                (255, 252, 244, 255), (214, 190, 164, 255), 6)
    ellipse(d, 452, 150, 560, 230, (255, 255, 255, 220))   # top light
    d.rounded_rectangle(box(392, 272, 632, 338), radius=sc(26),
                        fill=(255, 248, 232, 255), outline=INK,
                        width=int(sc(7)))
    for x in (440, 512, 584):                              # band pleats
        d.line(pts([(x, 284), (x, 326)]), fill=(224, 200, 172, 255),
               width=int(sc(6)))
    rng = random.Random(7)                                 # flour specks
    for _ in range(26):
        x, y = rng.uniform(390, 634), rng.uniform(120, 330)
        r = rng.uniform(3, 9)
        ellipse(d, x - r, y - r, x + r, y + r, (255, 255, 255, 200))
    layer = layer.rotate(11, resample=Image.BICUBIC,
                         center=(sc(512), sc(330)))
    img.alpha_composite(layer)


def robot_head(img):
    d = ImageDraw.Draw(img, "RGBA")
    # ear caps / dials
    for cx in (330, 694):
        ellipse(d, cx - 42, 408, cx + 42, 492, GOLD, INK, 7)
        ellipse(d, cx - 17, 433, cx + 17, 467, CORAL, INK, 5)
    # big cream face: charm lives here, so it stays large and clean
    blob(d, [(512, 300), (648, 330), (678, 452), (620, 562),
             (512, 592), (404, 562), (346, 452), (376, 330)],
         CREAM, INK, 8)
    ellipse(d, 386, 336, 520, 430, (255, 255, 255, 170))   # forehead light
    # flour dusting: a smudge on the forehead and one cheek
    blob(d, [(402, 352), (448, 338), (472, 362), (440, 384), (404, 378)],
         (255, 255, 255, 215))
    blob(d, [(596, 478), (640, 470), (652, 502), (618, 520), (594, 506)],
         (255, 255, 255, 200))
    # raised earnest brows
    thick_curve(d, [(410, 392), (436, 382), (466, 382), (488, 390)], INK, 8)
    thick_curve(d, [(536, 390), (558, 382), (588, 382), (614, 392)], INK, 8)
    d.arc(box(372, 318, 652, 520), 205, 335, fill=(190, 160, 130, 200),
          width=int(sc(5)))  # forehead panel seam: tin, not skin
    for rx in (392, 632):
        ellipse(d, rx - 7, 548, rx + 7, 562, GOLD, INK, 4)  # cheek rivets
    # huge glossy eyes, pupils lifted proudly toward the viewer
    for cx in (448, 576):
        ellipse(d, cx - 43, 408, cx + 43, 500, (255, 255, 255, 255),
                INK, 6)
        ellipse(d, cx - 27, 424, cx + 27, 492, (52, 38, 44, 255))
        ellipse(d, cx - 16, 432, cx + 4, 456, (255, 255, 255, 255))
        ellipse(d, cx + 8, 466, cx + 20, 480, (255, 255, 255, 230))
    # rosy cheeks, button nose with a dot of flour on it
    ellipse(d, 378, 486, 448, 528, (250, 160, 140, 190))
    ellipse(d, 576, 486, 646, 528, (250, 160, 140, 190))
    ellipse(d, 496, 488, 528, 514, GOLD, INK, 5)
    ellipse(d, 506, 492, 518, 502, (255, 255, 255, 235))
    # open beaming smile with tongue
    d.pieslice(box(456, 484, 568, 578), 8, 172, fill=(122, 52, 44, 255),
               outline=INK, width=int(sc(7)))
    d.pieslice(box(486, 520, 538, 566), 0, 180, fill=(244, 128, 128, 255))
    # red neckerchief knot peeking over the loaf
    blob(d, [(512, 596), (472, 572), (452, 606), (486, 628)],
         CORAL, (190, 70, 58, 255), 5)
    blob(d, [(512, 596), (552, 572), (572, 606), (538, 628)],
         CORAL, (190, 70, 58, 255), 5)
    ellipse(d, 492, 578, 532, 616, (214, 76, 62, 255), INK, 5)


LOAF = [(198, 752), (238, 672), (350, 618), (468, 600), (612, 632),
        (742, 682), (856, 756), (748, 792), (638, 838), (465, 856),
        (302, 842), (212, 806)]


def loaf(img):
    """The star: huge bubble left, drooping pancake tail right."""
    shape = smooth_closed(LOAF)
    mask = Image.new("L", (W * S, W * S), 0)
    ImageDraw.Draw(mask).polygon(pts(shape), fill=255)
    crust = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    c = ImageDraw.Draw(crust, "RGBA")
    c.polygon(pts(shape), fill=(222, 150, 72, 255))
    ellipse(c, 170, 540, 700, 790, (242, 182, 96, 255))    # golden crown
    ellipse(c, 240, 560, 560, 720, (250, 205, 128, 220))   # lit bubble
    ellipse(c, 150, 760, 900, 930, (176, 102, 46, 190))    # toasted base
    ellipse(c, 690, 640, 890, 800, (196, 118, 52, 170))    # droop shade
    rng = random.Random(42)                                # crust speckle
    for _ in range(240):
        x, y = rng.uniform(200, 850), rng.uniform(580, 855)
        r = rng.uniform(2, 6)
        tone = rng.choice([(190, 112, 48, 150), (252, 214, 140, 150)])
        ellipse(c, x - r, y - r, x + r, y + r, tone)
    img.paste(crust, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # pale flour dust on the crown: blurred layer, no hard oval edges
    dust = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust, "RGBA")
    for cx, cy, rx, ry in ((400, 642, 96, 23), (572, 664, 74, 18),
                           (306, 686, 50, 15)):
        ellipse(dd, cx - rx, cy - ry, cx + rx, cy + ry,
                (255, 246, 224, 130))
    img.alpha_composite(dust.filter(ImageFilter.GaussianBlur(sc(11))))
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts(shape + [shape[0]]), fill=(122, 70, 34, 255),
           width=int(sc(9)), joint="curve")
    # the great bubble, straining up on the left, with a crack
    # three sourdough scores, cream flesh opening in the crust
    for x, y in ((372, 706), (494, 724), (612, 744)):
        # lens-shaped score: pale flesh opening between pointed ends
        blob(d, [(x, y + 16), (x + 30, y - 10), (x + 74, y - 20),
                 (x + 42, y + 8)], (255, 238, 200, 255),
             (150, 84, 36, 255), 5)
    # the tired right tip droops on its own; no extra knob needed


def hands_and_finish(img):
    d = ImageDraw.Draw(img, "RGBA")
    # cream mitts gripping both ends, fingers curled over the crust
    for cx, cy, side in ((238, 706, -1), (792, 668, 1)):
        ellipse(d, cx - 46, cy - 42, cx + 46, cy + 42, CREAM, INK, 7)
        for i in range(3):
            fx = cx - side * (2 + i * 16)  # fingers curl in over the crust
            thick_curve(d, [(fx, cy - 30), (fx + side * 7, cy - 2),
                            (fx, cy + 24)], (214, 170, 140, 255), 6)
        ellipse(d, cx - 30, cy - 34, cx + 6, cy - 8,
                 (255, 255, 255, 200))                     # floury mitt
    # steam curls: it has just come out of the oven
    for x, flip in ((244, 1), (780, -1)):
        path = [(x + flip * 26 * math.sin(i / 1.7), 622 - i * 15)
                for i in range(8)]
        thick_curve(d, path, (255, 255, 255, 115), 9)
    # flour puffs bursting around the presentation
    rng = random.Random(11)
    for cx, cy in ((168, 612), (872, 596), (196, 852), (848, 842)):
        for _ in range(7):
            x = cx + rng.uniform(-38, 38)
            y = cy + rng.uniform(-26, 26)
            r = rng.uniform(10, 26)
            ellipse(d, x - r, y - r * 0.72, x + r, y + r * 0.72,
                    (255, 255, 255, 185))
    for x, y, r in ((150, 470, 30), (878, 452, 34), (820, 300, 22),
                    (196, 300, 20), (512, 92, 18)):
        star(d, x, y, r, GOLD)                             # ta-da sparkle
    # flour footprints trailing in
    for x, y in ((330, 962), (420, 982), (612, 980), (700, 960)):
        ellipse(d, x - 20, y - 7, x + 20, y + 7, (255, 255, 255, 95))


def main():
    # gate: exactly 1024x1024 PNG at /output/entry.png, well under 1 MiB
    img = Image.new("RGBA", (W * S, W * S), (255, 233, 199, 255))
    background(img)
    robot_body(img)
    robot_head(img)
    chef_hat(img)
    loaf(img)
    hands_and_finish(img)
    img = img.convert("RGB").resize((W, W), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60,
                                             threshold=2))
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, "PNG", optimize=True)
    try:
        os.chmod(out, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
