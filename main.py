#!/usr/bin/env python3
"""Brewed to Perfection: A Sleepy Owl Barista's First Latte Art.

Procedural PIL illustration: a sleepy owl barista pours steamed milk
into an oversized foreground mug, revealing a hilariously crooked
latte-art heart. Drawn at 2x and downscaled for smooth edges.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersampling factor
W = H = 1024

# Palette: warm cream / caramel browns / teal accent
INK = (74, 46, 31)
WALL = (253, 232, 196)
WALL_LOW = (248, 214, 164)
SKY = (178, 226, 214)
SUN = (255, 205, 92)
WOOD = (139, 90, 52)
WOOD_D = (110, 68, 38)
OWL = (146, 96, 58)
OWL_D = (116, 72, 42)
OWL_L = (196, 144, 94)
FACE = (255, 240, 214)
BELLY = (255, 243, 222)
TEAL = (38, 128, 124)
TEAL_D = (27, 99, 96)
CREAM = (255, 250, 238)
COFFEE = (122, 72, 38)
COFFEE_D = (96, 54, 28)
MILK = (255, 252, 244)
BLUSH = (244, 150, 128)
BEAK = (240, 158, 56)
MUG = (38, 128, 124)
MUG_D = (27, 99, 96)
STEEL = (196, 206, 210)
STEEL_D = (140, 156, 162)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def bezier(p0, p1, p2, p3, n=48):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def curve(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    r = width / 2
    for x, y in (seq[0], seq[-1]):
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def heart_points(cx, cy, size, rot_deg, skew=0.0, yscale=1.0):
    """Parametric heart, deliberately lopsided: fat left lobe, tiny right
    lobe, bent tip, rotated so it looks ready to topple over."""
    raw = []
    for i in range(121):
        t = 2 * math.pi * i / 120
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        # asymmetry: stretch the left half, squash the right half
        if x < 0:
            x *= 1.34
            y *= 1.10
        else:
            x *= 0.64
            y *= 0.95
        # bend the tip sideways (lower part drifts right)
        if y < -4:
            x += (-y - 4) * 0.60
        raw.append((x, -y))
    a = math.radians(rot_deg)
    out = []
    for x, y in raw:
        x, y = x * size / 16.0, y * size / 16.0 * yscale
        x += skew * y
        out.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return out


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- cafe background -------------------------------------------------
    d.rectangle(box(0, 700, 1024, 1024), fill=WALL_LOW)
    # arched morning window, upper left behind the owl
    d.rounded_rectangle(box(56, 64, 356, 470), radius=sc(150), fill=SKY,
                        outline=INK, width=sc(9))
    d.ellipse(box(110, 120, 230, 240), fill=SUN)
    d.ellipse(box(190, 300, 330, 356), fill=(255, 252, 244, 220))
    d.ellipse(box(96, 330, 230, 380), fill=(255, 252, 244, 200))
    curve(d, [(206, 70), (206, 464)], INK, 7)
    curve(d, [(62, 270), (350, 270)], INK, 7)
    # hanging lamps, upper right
    for lx, ly in ((700, 150), (880, 110)):
        curve(d, [(lx, 0), (lx, ly - 46)], INK, 6)
        d.polygon(pts([(lx - 62, ly + 22), (lx + 62, ly + 22),
                       (lx + 30, ly - 48), (lx - 30, ly - 48)]),
                  fill=TEAL, outline=INK, width=sc(7))
        d.ellipse(box(lx - 24, ly + 8, lx + 24, ly + 52), fill=SUN,
                  outline=INK, width=sc(6))
        d.ellipse(box(lx - 78, ly + 30, lx + 78, ly + 96),
                  fill=(255, 205, 92, 60))
    # small shelf with jars, mid right (kept quiet)
    d.rounded_rectangle(box(800, 330, 992, 352), radius=sc(10), fill=WOOD,
                        outline=INK, width=sc(6))
    for jx, jc in ((826, BLUSH), (884, TEAL), (940, SUN)):
        d.rounded_rectangle(box(jx, 282, jx + 40, 332), radius=sc(10),
                            fill=jc, outline=INK, width=sc(6))
    # wooden counter
    d.rectangle(box(0, 856, 1024, 1024), fill=WOOD)
    d.rectangle(box(0, 856, 1024, 884), fill=WOOD_D)
    curve(d, [(0, 856), (1024, 856)], INK, 8)
    for py in (922, 972):
        curve(d, [(0, py), (1024, py)], (120, 76, 44), 5)

    # ---- owl body ---------------------------------------------------------
    # ear tufts (one flopped, one up) + one crooked head feather
    d.polygon(pts([(196, 250), (168, 128), (292, 196)]), fill=OWL_D,
              outline=INK, width=sc(8))
    d.polygon(pts([(452, 210), (540, 128), (512, 268)]), fill=OWL_D,
              outline=INK, width=sc(8))
    curve(d, bezier((368, 168), (356, 96), (404, 66), (452, 92)), OWL_D, 22)
    curve(d, bezier((368, 168), (356, 96), (404, 66), (452, 92)), OWL_L, 10)
    # body
    d.ellipse(box(150, 150, 590, 880), fill=OWL, outline=INK, width=sc(10))
    # ruffled side feathers
    for fx, fy in ((168, 420), (176, 510), (196, 600)):
        d.polygon(pts([(fx, fy), (fx - 34, fy + 44), (fx + 26, fy + 58)]),
                  fill=OWL_D, outline=INK, width=sc(6))
    # belly
    d.ellipse(box(240, 520, 520, 860), fill=BELLY)
    # face disc
    d.ellipse(box(196, 206, 548, 560), fill=FACE, outline=INK, width=sc(7))
    # brow / sleepy heavy lids area shading
    d.pieslice(box(226, 252, 372, 398), start=180, end=360, fill=(246, 220, 182))
    d.pieslice(box(384, 252, 524, 398), start=180, end=360, fill=(246, 220, 182))

    # left eye: nearly shut, heavy lid (the sleepy one)
    d.ellipse(box(252, 306, 348, 402), fill=CREAM, outline=INK, width=sc(7))
    d.ellipse(box(282, 338, 320, 380), fill=INK)
    d.pieslice(box(246, 268, 354, 384), start=180, end=360, fill=OWL_L,
               outline=INK, width=sc(7))
    curve(d, bezier((252, 340), (292, 360), (320, 360), (350, 338)), INK, 8)
    # under-eye bag
    curve(d, bezier((262, 420), (296, 438), (322, 438), (342, 418)),
          (196, 144, 94), 6)
    # right eye: open, big, but drooping lid
    d.ellipse(box(404, 292, 500, 410), fill=CREAM, outline=INK, width=sc(7))
    d.ellipse(box(426, 318, 482, 390), fill=INK)
    d.ellipse(box(440, 330, 462, 354), fill=CREAM)
    d.pieslice(box(398, 252, 506, 368), start=180, end=360, fill=OWL_L,
               outline=INK, width=sc(7))
    curve(d, bezier((414, 430), (444, 446), (474, 446), (494, 428)),
          (196, 144, 94), 6)
    # blush cheeks
    d.ellipse(box(222, 430, 296, 476), fill=(244, 150, 128, 190))
    d.ellipse(box(462, 430, 536, 476), fill=(244, 150, 128, 190))
    # tiny yawning beak
    d.polygon(pts([(344, 414), (402, 414), (373, 452)]), fill=BEAK,
              outline=INK, width=sc(7))
    d.ellipse(box(356, 442, 392, 486), fill=(146, 72, 52), outline=INK,
              width=sc(6))
    d.ellipse(box(364, 462, 386, 484), fill=BLUSH)

    # apron (teal) with straps, neck bow, pocket
    d.polygon(pts([(268, 560), (492, 560), (540, 856), (222, 856)]),
              fill=TEAL, outline=INK, width=sc(9))
    curve(d, bezier((292, 566), (320, 500), (440, 500), (470, 566)), TEAL_D, 20)
    curve(d, bezier((292, 566), (320, 500), (440, 500), (470, 566)), TEAL, 11)
    d.ellipse(box(352, 528, 390, 562), fill=BLUSH, outline=INK, width=sc(6))
    d.polygon(pts([(356, 545), (306, 522), (310, 570)]), fill=BLUSH,
              outline=INK, width=sc(6))
    d.polygon(pts([(386, 545), (436, 522), (432, 570)]), fill=BLUSH,
              outline=INK, width=sc(6))
    d.rounded_rectangle(box(318, 712, 446, 806), radius=sc(18), fill=TEAL_D,
                        outline=INK, width=sc(7))
    # tiny spoon in pocket
    curve(d, [(420, 714), (446, 656)], STEEL_D, 10)
    d.ellipse(box(430, 624, 466, 668), fill=STEEL, outline=INK, width=sc(6))
    # apron waist ties trailing at the side
    curve(d, bezier((232, 640), (168, 668), (150, 724), (182, 764)), TEAL_D, 16)
    curve(d, bezier((232, 640), (168, 668), (150, 724), (182, 764)), TEAL, 8)

    # left wing resting on counter, right wing reaching to pitcher
    d.ellipse(box(128, 560, 268, 800), fill=OWL_D, outline=INK, width=sc(9))
    for wy in (650, 706, 758):
        curve(d, bezier((158, wy), (196, wy + 26), (228, wy + 26), (252, wy)),
              OWL, 7)
    # feet on the counter
    for fx in (272, 428):
        for toe in (-26, 0, 26):
            curve(d, bezier((fx, 852), (fx + toe, 884), (fx + toe, 892),
                            (fx + toe * 1.25, 896)), BEAK, 13)

    # ---- milk pitcher held by the right wing ------------------------------
    # wing arm behind pitcher
    curve(d, bezier((520, 620), (596, 560), (640, 520), (676, 496)), OWL_D, 64)
    curve(d, bezier((520, 620), (596, 560), (640, 520), (676, 496)), OWL, 44)
    # pitcher body, tilted toward the mug
    d.polygon(pts([(618, 470), (742, 430), (776, 548), (700, 612),
                   (622, 584)]), fill=STEEL, outline=INK, width=sc(9))
    d.polygon(pts([(618, 470), (742, 430), (756, 486), (632, 524)]),
              fill=(226, 234, 236))
    # spout lip
    d.polygon(pts([(742, 430), (800, 452), (758, 486)]), fill=STEEL,
              outline=INK, width=sc(8))
    # handle
    curve(d, bezier((632, 486), (578, 500), (580, 562), (634, 578)),
          STEEL_D, 20)
    curve(d, bezier((632, 486), (578, 500), (580, 562), (634, 578)), STEEL, 10)
    # wing tip gripping the pitcher
    d.ellipse(box(596, 512, 686, 580), fill=OWL_D, outline=INK, width=sc(8))
    for wy in (526, 552):
        curve(d, bezier((618, wy), (642, wy + 14), (660, wy + 12), (674, wy)),
              OWL_L, 6)

    # ---- oversized foreground mug -----------------------------------------
    # saucer shadow + saucer
    d.ellipse(box(520, 918, 1010, 992), fill=(0, 0, 0, 55))
    d.ellipse(box(548, 896, 986, 972), fill=CREAM, outline=INK, width=sc(8))
    d.ellipse(box(616, 912, 918, 958), fill=(238, 222, 196))
    # handle (behind body edge)
    d.ellipse(box(884, 700, 1012, 884), fill=None, outline=MUG_D, width=sc(46))
    d.ellipse(box(884, 700, 1012, 884), fill=None, outline=MUG, width=sc(30))
    d.ellipse(box(884, 700, 1012, 884), fill=None, outline=INK, width=sc(4))
    # mug body
    d.rounded_rectangle(box(548, 648, 936, 936), radius=sc(64), fill=MUG,
                        outline=INK, width=sc(10))
    d.rectangle(box(548, 648, 936, 760), fill=MUG)  # square the top under rim
    curve(d, [(552, 652), (552, 872)], INK, 9)
    curve(d, [(932, 652), (932, 872)], INK, 9)
    # cream stripe + tiny crooked-heart badge echoing the latte
    d.rectangle(box(552, 812, 932, 852), fill=CREAM)
    curve(d, [(552, 812), (932, 812)], INK, 6)
    curve(d, [(552, 852), (932, 852)], INK, 6)
    # latte surface (big ellipse = the stage for the payoff)
    d.ellipse(box(540, 574, 944, 738), fill=CREAM, outline=INK, width=sc(10))
    d.ellipse(box(562, 590, 922, 724), fill=COFFEE)
    d.ellipse(box(562, 590, 922, 724), fill=None, outline=COFFEE_D, width=sc(6))
    # crema swirls
    curve(d, bezier((596, 690), (660, 706), (820, 706), (884, 682)),
          (168, 110, 62), 9)
    curve(d, bezier((612, 622), (700, 606), (800, 606), (872, 628)),
          (168, 110, 62), 8)

    # THE crooked heart: huge, lopsided, tipping over
    heart = heart_points(718, 654, 100, rot_deg=-13, skew=0.16, yscale=0.70)
    d.polygon(pts(heart), fill=MILK, outline=(122, 74, 38), width=sc(8))
    inner = heart_points(714, 650, 46, rot_deg=-16, skew=0.16, yscale=0.70)
    d.polygon(pts(inner), fill=(168, 110, 62))
    # small drip escaping from the bent tip
    d.ellipse(box(852, 682, 880, 704), fill=MILK)
    d.ellipse(box(884, 656, 902, 674), fill=MILK)
    d.ellipse(box(596, 618, 616, 634), fill=MILK)
    d.ellipse(box(812, 712, 830, 726), fill=MILK)

    # milk stream from spout to the heart (drawn over mug rim)
    stream = bezier((792, 462), (808, 536), (772, 592), (752, 626))
    curve(d, stream, (214, 196, 170), 13)
    curve(d, stream, MILK, 8)
    d.ellipse(box(740, 622, 766, 640), fill=MILK)

    badge = heart_points(742, 772, 30, rot_deg=-17, skew=0.08, yscale=0.9)
    d.polygon(pts(badge), fill=CREAM)
    for bx, by in ((118, 938), (186, 962), (468, 946)):
        d.ellipse(box(bx - 26, by - 18, bx + 26, by + 18), fill=COFFEE_D,
                  outline=INK, width=sc(5))
        curve(d, bezier((bx - 20, by), (bx - 6, by - 10), (bx + 8, by + 10),
                        (bx + 20, by)), (70, 40, 22), 6)
    # steam curls rising left of the mug (clear of the heart)
    for sx, sy, ph in ((884, 548, 2),):
        curl = [(sx + 22 * math.sin(ph + i / 9.0), sy - i * 3.4)
                for i in range(34)]
        curve(d, curl, (255, 255, 255, 215), 11)

    # ruffled feathers sticking out at odd angles
    d.polygon(pts([(208, 362), (142, 338), (184, 396), (152, 410), (206, 428)]),
              fill=OWL_L, outline=INK, width=sc(7))
    d.polygon(pts([(196, 566), (128, 540), (168, 600), (136, 618), (200, 632)]),
              fill=OWL_L, outline=INK, width=sc(7))
    # sleepy "Z" drifting from the owl's head (drawn strokes, no font)
    for zx, zy, zs in ((548, 268, 28), (592, 206, 38)):
        curve(d, [(zx, zy), (zx + zs, zy), (zx, zy + zs), (zx + zs, zy + zs)],
              TEAL_D, 9)

    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    draw().save(path, "PNG", optimize=True)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
