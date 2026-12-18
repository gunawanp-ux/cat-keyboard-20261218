#!/usr/bin/env python3
"""Cat caught on the keyboard, denying everything.
Caption-free procedural illustration (PIL only), 1024x1024.
Writes /output/entry.png when run by the grader, preview.png beside itself.
Screen shows abstract gibberish glyphs only - no readable words.
"""
import math
import os
import random
from PIL import Image, ImageDraw

S = 3
W = H = 1024
INK = (38, 34, 54)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (36, 48, 78))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def p(self, x, y):
        return (x * S, y * S)

    def box(self, x0, y0, x1, y1):
        return [x0 * S, y0 * S, x1 * S, y1 * S]

    def ell(self, x0, y0, x1, y1, fill, outline=INK, w=7):
        self.d.ellipse(self.box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=int(w * S) if outline else 1)

    def circ(self, x, y, r, fill, outline=INK, w=7):
        self.ell(x - r, y - r, x + r, y + r, fill, outline, w)

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, w=7):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=rad * S,
                                 fill=fill, outline=outline,
                                 width=int(w * S) if outline else 1)

    def poly(self, pts, fill, outline=INK, w=7):
        pp = [self.p(x, y) for x, y in pts]
        self.d.polygon(pp, fill=fill)
        if outline:
            self.d.line(pp + [pp[0]], fill=outline, width=int(w * S), joint="curve")
            for x, y in pp:
                r = w * S / 2
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=outline)

    def line(self, pts, fill=INK, w=8):
        pp = [self.p(x, y) for x, y in pts]
        self.d.line(pp, fill=fill, width=int(w * S), joint="curve")
        for x, y in (pp[0], pp[-1]):
            r = w * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=8):
        self.d.arc(self.box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(w * S))

    def curve(self, pts, fill=INK, w=8, steps=60):
        out = []
        for i in range(steps + 1):
            t = i / steps
            if len(pts) == 3:
                (ax, ay), (bx, by), (cx, cy) = pts
                x = (1 - t) ** 2 * ax + 2 * (1 - t) * t * bx + t * t * cx
                y = (1 - t) ** 2 * ay + 2 * (1 - t) * t * by + t * t * cy
            else:
                (ax, ay), (bx, by), (cx, cy), (dx, dy) = pts
                x = ((1 - t) ** 3 * ax + 3 * (1 - t) ** 2 * t * bx
                     + 3 * (1 - t) * t * t * cx + t ** 3 * dx)
                y = ((1 - t) ** 3 * ay + 3 * (1 - t) ** 2 * t * by
                     + 3 * (1 - t) * t * t * cy + t ** 3 * dy)
            out.append((x, y))
        self.line(out, fill, w)
        return out

    def star(self, x, y, r, fill, rot=-90):
        pts = []
        for i in range(10):
            ang = math.radians(rot + i * 36)
            rad = r if i % 2 == 0 else r * 0.45
            pts.append((x + rad * math.cos(ang), y + rad * math.sin(ang)))
        self.poly(pts, fill, INK, 5)

    def pawprint(self, x, y, r, fill):
        self.ell(x - r, y - r * 0.7, x + r, y + r * 0.9, fill, None)
        for dx, dy in ((-1.05, -0.85), (-0.36, -1.25), (0.36, -1.25), (1.05, -0.85)):
            self.circ(x + dx * r, y + dy * r, r * 0.42, fill, None)

    def save(self):
        out = self.img.resize((W, H), Image.LANCZOS)
        here = os.path.dirname(os.path.abspath(__file__))
        try:
            out.save(os.path.join(here, "preview.png"), optimize=True)
        except OSError:
            pass
        try:
            os.makedirs("/output", exist_ok=True)
            out.save("/output/entry.png", optimize=True)
        except OSError:
            out.save(os.path.join(here, "entry.png"), optimize=True)


def glyph(c, x, y, kind, col):
    """One abstract gibberish glyph: squiggle, ring, cross, zigzag, dot-pair."""
    if kind == 0:      # flat wave, deliberately not letter-shaped
        pts = [(x + i * 4, y - 6 + (7 if i % 2 else -7)) for i in range(8)]
        c.line(pts, col, 6)
    elif kind == 1:    # spiral scribble
        pts = []
        for i in range(26):
            a = i * 0.55
            r = 2 + i * 0.42
            pts.append((x + 13 + r * math.cos(a), y - 6 + r * math.sin(a) * 0.8))
        c.line(pts, col, 5)
    elif kind == 2:    # asterisk burst
        for a in (0, 60, 120):
            dx, dy = 12 * math.cos(math.radians(a)), 12 * math.sin(math.radians(a))
            c.line([(x + 12 - dx, y - 6 - dy), (x + 12 + dx, y - 6 + dy)], col, 6)
    elif kind == 3:    # loose zigzag scribble
        c.line([(x, y - 12), (x + 9, y + 2), (x + 17, y - 13), (x + 26, y - 1)], col, 6)
    elif kind == 4:
        c.circ(x + 5, y - 6, 5, col, None)
        c.circ(x + 20, y - 6, 5, col, None)
    else:
        c.arc(x, y - 16, x + 24, y + 6, 180, 360, col, 6)
        c.line([(x + 24, y - 5), (x + 24, y + 4)], col, 6)


def background(c):
    top, bot = (30, 42, 76), (58, 84, 118)
    for y in range(H):
        c.d.line([(0, y * S), (W * S, y * S)], fill=lerp(top, bot, y / H), width=S)
    for x, y, r in ((90, 90, 5), (940, 70, 6), (860, 180, 4), (60, 300, 4),
                    (970, 330, 5), (150, 170, 4)):       # late-night sparkles
        c.star(x, y, r * 3, (255, 224, 140))
    # desk
    c.d.rectangle(c.box(0, 820, W, H), fill=(122, 82, 58))
    c.line([(0, 820), (W, 820)], INK, 8)
    for x in range(40, W, 190):
        c.line([(x, 820), (x - 60, H)], (102, 66, 46), 5)


def monitor(c):
    # big glowing monitor behind-left, screen full of typed gibberish
    c.poly([(468, 560), (560, 560), (596, 700), (432, 700)], (52, 58, 84), INK, 8)
    c.ell(392, 684, 636, 730, (52, 58, 84), INK, 8)    # stand foot
    c.rrect(56, 84, 664, 580, 30, (40, 46, 72), INK, 10)
    # screen glow spilling out
    c.rrect(40, 68, 680, 596, 36, (140, 220, 255, 60), None)
    c.rrect(84, 112, 636, 552, 18, (196, 240, 255), None)
    c.rrect(84, 112, 636, 552, 18, None, (120, 200, 235), 6)
    # window dots (shapes only)
    for i, col in enumerate(((240, 110, 110), (250, 200, 90), (120, 220, 150))):
        c.circ(122 + i * 42, 146, 13, col, INK, 4)
    c.line([(84, 178), (636, 178)], (150, 205, 235), 6)
    rng = random.Random(20261218)
    cols = [(52, 90, 140), (90, 130, 190), (200, 90, 120), (70, 160, 140)]
    for row in range(7):
        y = 226 + row * 46
        x = 118 + (row % 3) * 26
        while x < 560:
            glyph(c, x, y, rng.randrange(6), cols[rng.randrange(4)])
            x += rng.choice((40, 46, 54, 72))
            if rng.random() < 0.16:
                x += 34                                  # word gaps
    # paw prints walked across the screen: the smoking gun
    c.pawprint(212, 478, 26, (90, 150, 205, 200))
    c.pawprint(300, 414, 22, (90, 150, 205, 170))
    c.pawprint(196, 348, 19, (90, 150, 205, 150))
    # blinking cursor block at the end of the gibberish
    c.rrect(588, 486, 612, 524, 4, (52, 90, 140), None)


def keyboard(c):
    # huge keyboard in the foreground, cat is sitting on it
    c.poly([(96, 736), (928, 736), (1004, 1010), (20, 1010)], (66, 72, 104), INK, 10)
    c.poly([(116, 756), (908, 756), (972, 986), (52, 986)], (84, 92, 128), None)
    rows = [(772, 806, 128, 896), (820, 862, 112, 912), (876, 926, 96, 928)]
    pressed = {(0, 9), (0, 10), (1, 4), (1, 11), (2, 6), (2, 7)}
    for ri, (y0, y1, x0, x1) in enumerate(rows):
        n = 13
        kw = (x1 - x0) / n
        for i in range(n):
            kx0 = x0 + i * kw + 5
            kx1 = x0 + (i + 1) * kw - 5
            drop = 9 if (ri, i) in pressed else 0       # keys held down
            col = (250, 205, 110) if (ri, i) in pressed else (226, 232, 246)
            c.rrect(kx0, y0 + drop, kx1, y1 + drop, 9, col, INK, 5)
    # spacebar, tail is pressing it too
    c.rrect(330, 940, 700, 982, 12, (250, 205, 110), INK, 6)
    c.rrect(140, 940, 300, 982, 12, (226, 232, 246), INK, 5)
    c.rrect(730, 940, 884, 982, 12, (226, 232, 246), INK, 5)
    # keycaps popped off and flying
    for x, y, a in ((150, 700, -18), (948, 640, 22), (86, 566, 40)):
        c.rrect(x - 30, y - 24, x + 30, y + 24, 10, (240, 244, 252), INK, 6)
        c.circ(x, y, 9, (170, 182, 210), None)
    c.arc(96, 640, 206, 730, 200, 320, (255, 224, 140), 8)
    c.arc(820, 556, 932, 648, 200, 320, (255, 224, 140), 8)


def cat(c):
    GRY, GRYD, CRM = (148, 156, 178), (104, 112, 138), (246, 240, 232)
    # tail snaking round to press the spacebar, mouse dangling off it
    c.curve([(872, 760), (986, 830), (900, 952), (716, 962)], INK, 58)
    c.curve([(872, 760), (986, 830), (900, 952), (716, 962)], GRY, 46)
    for t in (0.3, 0.5, 0.7):
        x = 872 + 60 * math.sin(t * 3.4)
        y = 760 + 200 * t
        c.line([(x - 18, y - 14), (x + 16, y + 18)], GRYD, 12)
    c.line([(716, 962), (660, 906)], INK, 6)            # mouse cord
    c.ell(606, 852, 684, 922, (240, 120, 130), INK, 7)  # knocked mouse
    c.line([(645, 856), (645, 892)], INK, 6)
    # body plonked squarely on the keys
    c.ell(430, 470, 916, 856, GRY, INK, 10)
    c.ell(540, 620, 820, 850, CRM, None)
    for i, x in enumerate((540, 650, 760)):
        c.arc(x - 44, 492 + (i % 2) * 12, x + 44, 616, 200, 340, GRYD, 14)
    # hind paw splayed on the keys, toe beans showing
    c.ell(776, 770, 922, 872, GRY, INK, 9)
    c.ell(820, 798, 884, 852, (250, 170, 185), INK, 5)
    for dx, dy in ((-36, -4), (0, -18), (36, -4)):
        c.circ(852 + dx, 812 + dy, 14, (250, 170, 185), INK, 4)
    # ears: one up, one guiltily half-folded
    c.poly([(512, 330), (478, 178), (632, 252)], GRY, INK, 9)
    c.poly([(526, 300), (512, 222), (592, 262)], (250, 170, 185), None)
    c.poly([(796, 282), (926, 268), (850, 404)], GRY, INK, 9)
    c.poly([(804, 300), (884, 292), (840, 366)], (250, 170, 185), None)
    # big head, tilted, caught mid-crime
    c.circ(668, 428, 204, GRY, INK, 10)
    c.ell(560, 452, 788, 624, CRM, None)
    for x in (606, 668, 730):
        c.line([(x, 240), (x + (x - 668) // 6, 300)], GRYD, 14)
    # crooked halo: butter would not melt
    c.ell(548, 128, 792, 196, None, (255, 214, 92), 17)
    c.ell(548, 128, 792, 196, None, (255, 236, 170), 7)
    c.star(806, 138, 18, (255, 224, 140))
    c.star(530, 116, 13, (255, 224, 140))
    # huge innocent eyes, pupils slid sideways toward the screen
    c.ell(524, 356, 640, 486, (255, 255, 255), INK, 8)
    c.ell(690, 356, 806, 486, (255, 255, 255), INK, 8)
    c.circ(566, 428, 34, (84, 170, 120), INK, 6)
    c.circ(732, 428, 34, (84, 170, 120), INK, 6)
    c.circ(566, 428, 17, INK, None)
    c.circ(732, 428, 17, INK, None)
    c.circ(556, 412, 10, (255, 255, 255), None)
    c.circ(722, 412, 10, (255, 255, 255), None)
    c.circ(580, 446, 6, (255, 255, 255), None)
    c.circ(746, 446, 6, (255, 255, 255), None)
    # brows raised high in the middle: who, me?
    c.arc(522, 318, 636, 392, 195, 335, INK, 11)
    c.arc(692, 318, 806, 392, 205, 345, INK, 11)
    # nose, tiny whistling mouth, one fang
    c.poly([(642, 512), (694, 512), (668, 542)], (240, 110, 140), INK, 6)
    c.circ(668, 578, 17, (120, 60, 80), INK, 7)
    c.circ(662, 572, 6, (255, 200, 210), None)
    for sx in (-1, 1):
        for i, dy in enumerate((-12, 10, 32)):
            c.curve([(668 + sx * 88, 524 + dy),
                     (668 + sx * 196, 512 + dy * 2),
                     (668 + sx * 272, 556 + dy * 3)], (255, 255, 255), 6)
    c.circ(540, 534, 28, (250, 160, 170, 150), None)
    c.circ(796, 534, 28, (250, 160, 170, 150), None)
    # sweat drop of the truly innocent
    c.poly([(862, 380), (838, 430), (886, 430)], (140, 210, 250), INK, 5)
    c.circ(862, 428, 24, (140, 210, 250), INK, 5)
    # raised paw waving denial: was not me
    c.curve([(486, 640), (392, 560), (372, 452)], INK, 82)
    c.curve([(486, 640), (392, 560), (372, 452)], GRY, 70)
    c.ell(302, 330, 446, 474, GRY, INK, 9)
    c.ell(344, 392, 406, 448, (250, 170, 185), INK, 5)
    for dx, dy in ((-44, -34), (-15, -52), (15, -52), (44, -34)):
        c.circ(375 + dx, 398 + dy, 16, (250, 170, 185), INK, 4)
    for r in (96, 132):                                 # wave motion arcs
        c.arc(375 - r, 402 - r, 375 + r, 402 + r, 140, 235, (255, 224, 140), 9)
    # other paw still planted guiltily on the keys
    c.curve([(760, 680), (716, 764), (676, 820)], INK, 82)
    c.curve([(760, 680), (716, 764), (676, 820)], GRY, 70)
    c.ell(596, 786, 742, 886, GRY, INK, 9)
    for i in range(3):
        c.line([(636 + i * 36, 806), (636 + i * 36, 844)], GRYD, 8)
    # impact starbursts where the paw is mashing keys
    c.star(584, 800, 26, (255, 214, 92))
    c.star(756, 852, 20, (255, 214, 92))


def props(c):
    # tipped mug, coffee escaping across the desk
    c.poly([(66, 852), (150, 852), (138, 922), (78, 922)], (240, 150, 90), INK, 7)
    c.arc(128, 862, 182, 914, 270, 90, INK, 10)
    c.ell(150, 912, 292, 946, (110, 70, 44, 210), None)
    # papers scattered by the crime
    c.poly([(96, 962), (252, 930), (286, 990), (130, 1016)], (246, 244, 238), INK, 6)
    for i in range(3):
        c.line([(132, 968 + i * 14), (238, 946 + i * 14)], (170, 178, 200), 6)
    c.pawprint(196, 962, 13, (150, 158, 180))
    c.poly([(820, 950), (958, 922), (986, 982), (848, 1010)], (246, 244, 238), INK, 6)
    c.pawprint(904, 958, 13, (150, 158, 180))


def main():
    c = Canvas()
    background(c)
    monitor(c)
    keyboard(c)
    cat(c)
    props(c)
    c.save()


if __name__ == "__main__":
    main()
