#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

One editorial-cartoon picture, drawn deterministically with Pillow only:
a golden retriever sitting proudly in the middle of an exploded sofa
cushion, white fluff everywhere, wearing the calm of a dog certain that
nothing happened.  No text anywhere in the image.

Output: 1024x1024 PNG at $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2                      # supersample factor
W = H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

INK = (58, 40, 32)         # warm near-black outline
WALL = (246, 226, 196)
WALL_D = (238, 210, 172)
FLOOR = (176, 118, 78)
FLOOR_D = (158, 102, 66)
RUG = (154, 74, 62)
RUG_D = (134, 60, 50)
SOFA = (72, 110, 116)      # teal sofa, pops against the golden dog
SOFA_D = (56, 90, 96)
SOFA_L = (92, 132, 138)
CUSHION = (86, 124, 130)
FLUFF = (255, 253, 248)
FLUFF_SH = (226, 222, 214)
GOLD = (232, 170, 84)
GOLD_D = (205, 140, 62)
GOLD_L = (246, 200, 122)
CREAM = (252, 230, 196)
NOSE = (52, 36, 34)
PINK = (226, 140, 140)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Pen:
    def __init__(self, d):
        self.d = d

    def rr(self, b, r, fill, outline=INK, w=7):
        self.d.rounded_rectangle(box(*b), radius=sc(r), fill=fill,
                                 outline=outline, width=sc(w))

    def ell(self, b, fill, outline=INK, w=7):
        self.d.ellipse(box(*b), fill=fill, outline=outline, width=sc(w))

    def poly(self, seq, fill, outline=INK, w=7):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline, width=sc(w),
                        joint="curve")

    def line(self, seq, fill=INK, w=7):
        self.d.line(pts(seq), fill=fill, width=sc(w), joint="curve")

    def arc(self, b, a0, a1, fill=INK, w=7):
        self.d.arc(box(*b), a0, a1, fill=fill, width=sc(w))


def fluff(p, cx, cy, r, rng, n=7, outline_w=5):
    """A cloud of stuffing: overlapping white lobes, one soft outline feel."""
    lobes = []
    for i in range(n):
        ang = 2 * math.pi * i / n + rng.uniform(-0.25, 0.25)
        dist = r * rng.uniform(0.35, 0.62)
        lr = r * rng.uniform(0.42, 0.62)
        lobes.append((cx + dist * math.cos(ang), cy + dist * math.sin(ang) * 0.78, lr))
    lobes.append((cx, cy, r * 0.66))
    # shadow pass slightly lower, then white lobes, then sparse outline arcs
    for x, y, lr in lobes:
        p.ell((x - lr, y - lr * 0.82 + 6, x + lr, y + lr * 0.82 + 6),
              FLUFF_SH, outline=None, w=1)
    for x, y, lr in lobes:
        p.ell((x - lr, y - lr * 0.82, x + lr, y + lr * 0.82),
              FLUFF, outline=None, w=1)
    for x, y, lr in lobes[::2]:
        p.arc((x - lr, y - lr * 0.82, x + lr, y + lr * 0.82),
              rng.uniform(140, 190), rng.uniform(320, 380),
              fill=(205, 199, 188), w=outline_w)
    # one soft inner curl so it reads as stuffing, not snow or scribble
    x = cx + rng.uniform(-r * 0.3, r * 0.3)
    y = cy + rng.uniform(-r * 0.2, r * 0.2)
    rr_ = r * 0.2
    p.arc((x - rr_, y - rr_ * 0.7, x + rr_, y + rr_ * 0.7),
          30, 260, fill=(218, 212, 202), w=4)


def pawprint(p, cx, cy, size, ang_deg, fill):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def rot(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    pad = [rot(dx * size, dy * size) for dx, dy in
           [(-0.55, 0.35), (-0.6, -0.05), (-0.3, -0.38), (0.3, -0.38),
            (0.6, -0.05), (0.55, 0.35), (0.25, 0.55), (-0.25, 0.55)]]
    p.poly(pad, fill, outline=None)
    for dx, dy in [(-0.62, -0.55), (-0.22, -0.78), (0.22, -0.78), (0.62, -0.55)]:
        x, y = rot(dx * size, dy * size)
        r = size * 0.24
        p.ell((x - r, y - r * 1.25, x + r, y + r * 1.25), fill, outline=None)


def draw():
    rng = random.Random(20261218)
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(ImageDraw.Draw(img))

    # ---- room: wall, wainscot line, floorboards, rug ---------------------
    p.d.rectangle(box(0, 700, W, H), fill=FLOOR)
    for y in (760, 830, 905, 975):
        p.line([(0, y), (W, y)], fill=FLOOR_D, w=4)
    for x, y in [(120, 760), (520, 830), (860, 760), (300, 905), (700, 975)]:
        p.line([(x, y), (x, y + 62)], fill=FLOOR_D, w=4)
    p.line([(0, 700), (W, 700)], fill=INK, w=6)
    # picture frame on the wall, deliberately crooked (collateral damage)
    p.poly([(96, 118), (300, 96), (316, 262), (112, 286)], (250, 244, 230), w=8)
    p.poly([(126, 146), (274, 128), (286, 240), (140, 258)], (196, 216, 222), w=5)
    p.ell((196, 150, 244, 198), (246, 196, 92), outline=None)          # sun
    p.poly([(140, 258), (200, 200), (246, 238), (286, 240), (140, 258)],
           (120, 158, 110), outline=None)                               # hills
    # wall clock, also knocked askew
    p.ell((742, 92, 862, 212), (250, 244, 230), w=8)
    p.line([(802, 152), (802, 112)], w=7)
    p.line([(802, 152), (834, 168)], w=7)
    p.ell((794, 144, 810, 160), INK, outline=None)
    # rug
    p.ell((70, 800, 954, 1010), RUG, w=7)
    p.ell((130, 828, 894, 986), RUG_D, outline=None)
    p.ell((196, 852, 828, 964), RUG, outline=None)

    # ---- sofa -------------------------------------------------------------
    # legs
    for x in (196, 788):
        p.rr((x, 742, x + 34, 806), 8, (96, 62, 40), w=6)
    # backrest
    p.rr((150, 348, 874, 640), 56, SOFA, w=9)
    p.rr((150, 348, 874, 430), 56, SOFA_L, outline=None)
    p.line([(150, 430), (874, 430)], fill=SOFA_D, w=5)
    # back cushions: left + right intact, centre one is GONE (burst)
    p.rr((196, 396, 392, 612), 34, CUSHION, w=7)
    p.rr((632, 396, 828, 612), 34, CUSHION, w=7)
    for bx in (294, 730):
        p.ell((bx - 9, 494, bx + 9, 512), SOFA_D, outline=None)         # button
    # the burst centre back-cushion: torn shell behind the dog
    p.poly([(408, 612), (404, 452), (452, 408), (512, 438), (572, 404),
            (618, 448), (616, 612)], SOFA_D, w=7)
    # arms
    p.rr((118, 486, 252, 758), 48, SOFA, w=9)
    p.rr((772, 486, 906, 758), 48, SOFA, w=9)
    p.ell((118, 462, 252, 548), SOFA_L, w=8)
    p.ell((772, 462, 906, 548), SOFA_L, w=8)
    # seat base + intact side seat cushions
    p.rr((150, 640, 874, 772), 30, SOFA_D, w=9)
    p.rr((196, 600, 400, 700), 30, CUSHION, w=7)
    p.rr((624, 600, 828, 700), 30, CUSHION, w=7)
    p.line([(214, 646), (382, 646)], fill=SOFA_L, w=6)
    p.line([(642, 646), (810, 646)], fill=SOFA_L, w=6)
    # centre seat cushion: split open, fabric flaps peeled back
    p.poly([(400, 700), (404, 616), (470, 648), (512, 622), (556, 650),
            (620, 614), (624, 700)], SOFA_D, w=7)
    p.poly([(404, 616), (452, 588), (486, 640), (440, 668)], CUSHION, w=6)   # flap L
    p.poly([(620, 614), (576, 584), (540, 640), (588, 668)], CUSHION, w=6)   # flap R
    # loose threads curling from the burst seam
    for x0, y0, x1, y1 in [(452, 420, 424, 372), (580, 412, 612, 366),
                           (410, 520, 366, 500), (616, 520, 660, 496)]:
        p.arc((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)),
              0, 300, fill=(240, 236, 224), w=4)

    # ---- erupting stuffing behind / around the dog -----------------------
    fluff(p, 512, 470, 168, rng, n=9)          # big eruption halo
    fluff(p, 368, 548, 84, rng, n=7)
    fluff(p, 656, 548, 84, rng, n=7)
    fluff(p, 512, 648, 150, rng, n=9)          # throne pile he sits in

    # ---- the dog: planted dead-centre, chin up, denying everything ------
    # tail curled along the seat to the right, feathery tip in the fluff
    p.poly([(606, 688), (700, 706), (756, 684), (742, 646), (662, 648),
            (600, 660)], GOLD_D, w=7)
    p.ell((700, 640, 762, 694), GOLD_L, w=6)
    p.arc((672, 648, 742, 700), 200, 330, fill=GOLD_D, w=5)
    p.arc((700, 652, 756, 694), 200, 330, fill=GOLD_D, w=5)
    # haunches
    p.ell((372, 566, 540, 724), GOLD, w=8)
    p.ell((484, 566, 652, 724), GOLD, w=8)
    # body, upright and proud
    p.poly([(430, 700), (436, 500), (470, 430), (554, 430), (590, 500),
            (594, 700)], GOLD, w=8)
    # cream chest bib
    p.poly([(472, 700), (476, 520), (512, 472), (548, 520), (552, 700)],
           CREAM, outline=None)
    for i in range(4):                          # chest feathering
        y = 548 + i * 38
        p.arc((484, y, 540, y + 44), 15, 165, fill=GOLD_L, w=5)
    # front legs, straight as table legs, paws planted in the fluff
    for x in (452, 532):
        p.rr((x, 566, x + 44, 706), 20, GOLD, w=7)
        p.ell((x - 8, 688, x + 56, 730), GOLD_L, w=7)
        p.line([(x + 14, 700), (x + 14, 720)], w=5)     # toe lines
        p.line([(x + 32, 700), (x + 32, 720)], w=5)
    # head, held high: broad retriever skull, not a spaniel
    p.ell((392, 232, 632, 456), GOLD, w=9)
    # ears: relaxed, rounded, flopped, utterly unbothered
    p.poly([(430, 262), (378, 300), (366, 392), (388, 462), (436, 474),
            (458, 420), (452, 312)], GOLD_D, w=8)
    p.poly([(594, 262), (646, 300), (658, 392), (636, 462), (588, 474),
            (566, 420), (572, 312)], GOLD_D, w=8)
    p.poly([(416, 330), (398, 416), (426, 448), (440, 372)], GOLD, outline=None)
    p.poly([(608, 330), (626, 416), (598, 448), (584, 372)], GOLD, outline=None)
    # forehead + muzzle
    p.ell((438, 356, 586, 466), CREAM, w=7)
    p.ell((472, 368, 552, 424), (252, 238, 214), outline=None)
    # nose
    p.ell((482, 372, 542, 414), NOSE, w=6)
    p.ell((494, 378, 518, 394), (120, 100, 96), outline=None)   # nose shine
    # mouth: one small, flat, innocent line. Nothing happened.
    p.line([(512, 414), (512, 432)], w=6)
    p.arc((478, 416, 512, 448), 20, 120, w=6)
    p.arc((512, 416, 546, 448), 60, 160, w=6)
    # eyes: heavy-lidded side-eye, pupils slid hard to his left
    for ex in (462, 562):
        p.ell((ex - 30, 306, ex + 30, 348), (255, 255, 252), w=6)
        p.ell((ex - 26, 314, ex + 2, 344), NOSE, outline=None)  # pupil, far left
        p.ell((ex - 20, 318, ex - 10, 328), (255, 255, 255), outline=None)
        p.arc((ex - 32, 298, ex + 32, 340), 180, 360, w=8)      # droopy lid line
    # raised innocent brows
    p.arc((424, 262, 500, 306), 195, 335, w=8)
    p.arc((524, 262, 600, 306), 205, 345, w=8)
    # cheek blush of pure innocence
    p.ell((424, 384, 466, 410), PINK, outline=None)
    p.ell((558, 384, 600, 410), PINK, outline=None)

    # torn cushion shell: two fabric panels peeled forward and drooping,
    # jagged inner edges with ripped stitching -- the burst itself
    for flip in (1, -1):
        def mx(dx):
            return 512 + flip * dx
        p.poly([(mx(96), 618), (mx(150), 640), (mx(128), 676), (mx(168), 700),
                (mx(150), 744), (mx(84), 736), (mx(78), 664)],
               CUSHION, w=7)
        p.poly([(mx(96), 618), (mx(150), 640), (mx(128), 676), (mx(112), 700),
                (mx(92), 664)], SOFA_D, outline=None)   # dark inside of shell
        for dx, dy in [(104, 646), (122, 682), (112, 714)]:
            p.line([(mx(dx), dy), (mx(dx + 16), dy + 10)],
                   fill=(240, 236, 224), w=5)           # ripped stitching
    # fluff wig: a proud white pompadour he has not noticed
    fluff(p, 496, 208, 68, rng, n=8)
    fluff(p, 572, 236, 36, rng, n=6)
    fluff(p, 626, 330, 30, rng, n=6)           # one blob stuck to an ear
    fluff(p, 512, 744, 100, rng, n=8)          # fluff lapping at the paws
    # front legs continue THROUGH the fluff to paws planted on top of it
    for x in (452, 532):
        p.poly([(x, 636), (x + 44, 636), (x + 44, 736), (x, 736)],
               GOLD, outline=None)
        p.line([(x, 636), (x, 736)], w=7)
        p.line([(x + 44, 636), (x + 44, 736)], w=7)
        p.ell((x - 12, 718, x + 60, 762), GOLD_L, w=7)
        p.line([(x + 10, 734), (x + 10, 752)], w=5)
        p.line([(x + 34, 734), (x + 34, 752)], w=5)

    # ---- fluff everywhere else: air, arms, floor drift --------------------
    for cx, cy, r in [(250, 330, 40), (792, 300, 46), (180, 470, 34),
                      (852, 452, 38), (330, 180, 30), (688, 158, 34),
                      (512, 108, 28), (120, 640, 36), (904, 636, 40)]:
        fluff(p, cx, cy, r, rng, n=6)
    fluff(p, 196, 512, 52, rng, n=7)           # on the left armrest
    fluff(p, 836, 512, 52, rng, n=7)           # on the right armrest
    fluff(p, 292, 672, 58, rng, n=7)           # spilled onto intact cushion
    fluff(p, 736, 678, 48, rng, n=6)
    # floor drift + a trail of pawprints leading away from the scene
    fluff(p, 300, 838, 104, rng, n=8)
    fluff(p, 712, 852, 116, rng, n=8)
    fluff(p, 512, 884, 88, rng, n=7)
    # prints pressed INTO the drift, darker than the fluff so they read
    pawprint(p, 352, 824, 30, -18, (206, 196, 182))
    pawprint(p, 668, 838, 30, 14, (206, 196, 182))
    pawprint(p, 496, 884, 32, -10, (206, 196, 182))
    pawprint(p, 576, 938, 30, 12, (120, 52, 44))     # last one on the bare rug
    for cx, cy, r in [(150, 884, 34), (884, 896, 38), (640, 950, 30),
                      (238, 958, 28), (820, 790, 30), (196, 776, 26)]:
        fluff(p, cx, cy, r, rng, n=6)
    # a few single feathers of stuffing still drifting down
    for x, y in [(286, 250), (740, 220), (640, 330), (372, 120), (150, 560)]:
        p.ell((x - 16, y - 9, x + 16, y + 9), FLUFF, outline=(196, 190, 180), w=4)

    return img.resize((W, H), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    draw().save(path)
    print(f"wrote {path} ({W}x{H})")


if __name__ == "__main__":
    main()
