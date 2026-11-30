"""Pixel-art character sheets for Market.io.

Each sheet: 4 rows (down, left, right, up) x 4 walk frames, 128x128 per frame.
Characters are drawn on a 64x64 grid and scaled 2x with nearest neighbour,
then outlined, matching the chunky look of the original player sheet.
Usage: python3 chars.py <out_dir>
"""
import sys
from PIL import Image

G = 64
OUTLINE = (34, 24, 43, 255)


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


class Grid:
    def __init__(self):
        self.p = [[None] * G for _ in range(G)]

    def px(self, x, y, c):
        if 0 <= x < G and 0 <= y < G and c is not None:
            self.p[y][x] = None if c == 'clear' else (hexc(c) if isinstance(c, str) else c)

    def r(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < G and 0 <= y < G else None

    def outline(self):
        add = []
        for y in range(G):
            for x in range(G):
                if self.p[y][x] is None and any(self.get(x + dx, y + dy) not in (None, OUTLINE) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    add.append((x, y))
        for x, y in add:
            self.p[y][x] = OUTLINE

    def mirrored(self):
        g = Grid()
        g.p = [row[::-1] for row in self.p]
        return g

    def image(self):
        im = Image.new('RGBA', (G, G), (0, 0, 0, 0))
        for y in range(G):
            for x in range(G):
                if self.p[y][x]:
                    im.putpixel((x, y), self.p[y][x])
        return im.resize((G * 2, G * 2), Image.NEAREST)


# ---------------------------------------------------------------- characters
GILVAN = dict(
    skin='#c98b62', skin_sh='#a86d4b', lip='#9c4f45', blush=None,
    hair='#231a16', hair_hi='#3d2e27', hair_style='short', beard='full', beard_c='#231a16',
    hat=False, glasses=False, eyes_lidded=False,
    shirt='#7d1f40', shirt_sh='#5b1530', shirt_hi='#a03a5e', shirt_style='button_rolled',
    pants='#1f1f2b', pants_sh='#15151f', shoes='#1f2a4a', sole='#e9e9ee', torso_w=18,
)
WATLA = dict(
    skin='#a8724f', skin_sh='#875838', lip='#7d4538', blush=None,
    hair='#171011', hair_hi='#3a2a2c', hair_style='curly_long', beard='goatee', beard_c='#1d1414',
    hat=True, glasses=False, eyes_lidded=True,
    shirt='#3b2445', shirt_sh='#2a1832', shirt_hi='#56365f', shirt_style='jacket',
    pants='#24242f', pants_sh='#181822', shoes='#ececf1', sole='#2a2a33', torso_w=18,
)
FRANCISCO = dict(
    skin='#e9b597', skin_sh='#c98f73', lip='#b0675b', blush='#efa48c',
    hair='#2b2420', hair_hi='#463a33', hair_style='receding', beard=None, beard_c=None,
    hat=False, glasses=True, eyes_lidded=False,
    shirt='#f1f2f0', shirt_sh='#c9ced3', shirt_hi='#ffffff', shirt_style='button_dots',
    pants='#4a5060', pants_sh='#373c49', shoes='#1d1d24', sole='#3a3a44', torso_w=20,
)


def curls(g, x0, x1, y0, y1, c, hh):
    """Curly hair mass with a jagged bottom edge and ringlet highlights."""
    jag = [0, 2, 3, 1, 2, 0, 3, 1]
    for i, x in enumerate(range(x0, x1)):
        g.r(x, y0, 1, y1 - y0 - jag[i % len(jag)], c)
    for yy in range(y0 + 1, y1 - 2, 2):
        for xx in range(x0 + (yy % 4) // 2, x1, 3):
            if g.get(xx, yy) == hexc(c): g.px(xx, yy, hh)

JARDESON = dict(
    skin='#c68b5e', skin_sh='#a46b44', lip='#9a5446', blush=None,
    hair='#1b1512', hair_hi='#3a2d26', hair_style='fade', beard=None, beard_c=None,
    hat=False, glasses=False, eyes_lidded=False, earbud=True,
    shirt='#f6f7f8', shirt_sh='#d3d8de', shirt_hi='#ffffff', shirt_style='tee',
    pants='#b6eac2', pants_sh='#8fd1a0', shoes='#f2f2f4', sole='#aeb3bd', torso_w=18, shorts=True,
)

LEG = [0, 2, 0, -2]      # stride offset per frame
BOB = [0, 1, 0, 1]       # body bob per frame


def legs_front(g, c, f, back=False):
    lift_l = 2 if LEG[f] > 0 else 0
    lift_r = 2 if LEG[f] < 0 else 0
    g.r(24, 44, 16, 3, c['pants'])
    for x0, lift, sh in ((24, lift_l, False), (33, lift_r, True)):
        g.r(x0, 46, 7, 7 - lift, c['pants_sh'] if sh else c['pants'])
        if c.get('shorts'):
            g.r(x0, 48, 7, 1, c['pants_sh'])
            g.r(x0, 49, 7, 3 - lift, 'clear')
            g.r(x0 + 1, 49, 5, 3 - lift, c['skin_sh'] if sh else c['skin'])
            g.r(x0 + 1, 51 - lift, 5, 1, '#ffffff')
        g.r(x0 - (1 if x0 == 24 else 0), 52 - lift, 8, 3, c['shoes'])
        g.r(x0 - (1 if x0 == 24 else 0), 55 - lift, 8, 1, c['sole'])
    g.r(31, 47, 2, 6, None) if False else None


def legs_side(g, c, f):
    off = LEG[f]
    # back leg first (darker), then front leg
    for x0, col, shoe_shift in ((31 - off, c['pants_sh'], 0), (28 + off, c['pants'], 0)):
        g.r(x0, 44, 6, 9, col)
        if c.get('shorts'):
            g.r(x0, 49, 6, 3, 'clear'); g.r(x0 + 1, 49, 4, 3, c['skin'] if col == c['pants'] else c['skin_sh']); g.r(x0 + 1, 51, 4, 1, '#ffffff')
        g.r(x0 - 2, 52, 8, 3, c['shoes'])
        g.r(x0 - 2, 55, 8, 1, c['sole'])
    g.r(28, 44, 9, 2, c['pants'])


def torso_front(g, c, b, back=False):
    w = c['torso_w']
    x0 = 32 - w // 2
    st = c['shirt_style']
    y0 = 31 + b
    g.r(x0, y0, w, 14 - b, c['shirt'])
    g.r(x0 + w - 3, y0 + 1, 3, 13 - b, c['shirt_sh'])
    g.r(x0, y0, w, 1, c['shirt_hi'])
    if st == 'button_dots':
        for yy in range(y0, 45):
            for xx in range(x0, x0 + w):
                if (xx % 4 == 1) and (yy % 4 == 2):
                    g.px(xx, yy, '#8e9aa6')
    if st == 'jacket':
        if back:
            for (px_, py_) in [(26, 35), (27, 36), (28, 37), (35, 34), (36, 35), (30, 40), (31, 41), (37, 40), (25, 42), (33, 38)]:
                g.px(px_, py_ + b, '#cbbfd6')
            g.r(25, y0, 14, 4, '#c9ccd6')
            g.r(26, y0 + 4, 12, 1, '#a9acb8')
            return
        # striped tee between open jacket panels
        g.r(28, y0, 8, 14 - b, '#f2f2f2')
        for yy in range(y0 + 2, 45, 2):
            g.r(28, yy, 8, 1, '#1c1c24')
        g.r(28, y0, 8, 1, '#1c1c24')
        g.r(27, y0 + 1, 1, 13 - b, '#c9ccd6')
        g.r(36, y0 + 1, 1, 13 - b, '#c9ccd6')
        g.r(24, y0 - 1, 4, 2, '#c9ccd6')
        g.r(36, y0 - 1, 4, 2, '#c9ccd6')
        for (px_, py_) in [(24, 35), (25, 36), (26, 37), (25, 40), (24, 41), (38, 34), (37, 35), (38, 39), (39, 40), (37, 42)]:
            g.px(px_, py_ + b, '#cbbfd6')
        # necklace with wooden pendant
        for i in range(6):
            g.px(29 + i // 3, y0 + 1 + i, '#6b4a2b')
            g.px(34 - i // 3, y0 + 1 + i, '#6b4a2b')
        g.r(31, y0 + 7, 2, 2, '#d9822b')
        g.r(30, y0 + 9, 4, 4, '#4a2a18')
        g.r(31, y0 + 10, 2, 2, '#c8a27a')
        return
    if st == 'tee':
        if back:
            g.r(x0 + 4, y0, w - 8, 1, c['shirt_sh'])
            return
        g.r(29, y0, 6, 1, c['skin']); g.r(30, y0 + 1, 4, 1, c['skin'])
        g.r(28, y0, 1, 2, c['shirt_sh']); g.r(35, y0, 1, 2, c['shirt_sh']); g.r(29, y0 + 2, 6, 1, c['shirt_sh'])
        g.r(35, y0 + 4, 2, 2, '#222222')                       # small chest logo
        g.px(30, y0 + 1, '#d9b44a'); g.px(33, y0 + 1, '#d9b44a')  # thin chain
        return
    if back:
        g.r(x0 + 4, y0, w - 8, 2, c['shirt_hi'])
        return
    # collar + open neck + placket
    g.r(29, y0, 6, 3, c['skin'])
    g.r(30, y0 + 3, 4, 1, c['skin'])
    g.r(27, y0, 2, 3, c['shirt_hi'])
    g.r(35, y0, 2, 3, c['shirt_hi'])
    g.px(29, y0 + 3, c['shirt_hi'])
    g.px(34, y0 + 3, c['shirt_hi'])
    g.r(31, y0 + 4, 2, 10 - b, c['shirt_sh'])
    for yy in range(y0 + 5, 45, 3):
        g.px(31, yy, c['shirt_hi'])
    if c['name'] == 'gilvan':
        g.r(35, y0 + 5, 2, 2, '#222222')  # little chest logo


def arms_front(g, c, f, b):
    w = c['torso_w']
    lx = 32 - w // 2 - 4
    rx = 32 + w // 2
    sw = [0, -1, 0, 1][f]
    for x0, s in ((lx, sw), (rx, -sw)):
        y0 = 32 + b + s
        if c['shirt_style'] == 'button_rolled':
            g.r(x0, y0, 4, 7, c['shirt'])
            g.r(x0, y0 + 6, 4, 2, c['shirt_hi'])
            g.r(x0, y0 + 8, 4, 4, c['skin'])
            g.r(x0, y0 + 12, 4, 3, c['skin_sh'] if x0 == rx else c['skin'])
        elif c['shirt_style'] == 'tee':
            g.r(x0, y0, 4, 5, c['shirt'] if x0 == lx else c['shirt_sh'])
            g.r(x0, y0 + 5, 4, 9, c['skin'] if x0 == lx else c['skin_sh'])
            if x0 == rx: g.r(x0, y0 + 11, 4, 1, '#dfe3e8')
        elif c['shirt_style'] == 'jacket':
            g.r(x0, y0, 4, 10, c['shirt'])
            g.px(x0 + 1, y0 + 3, '#cbbfd6'); g.px(x0 + 2, y0 + 6, '#cbbfd6')
            g.r(x0, y0 + 10, 4, 1, '#f2f2f2'); g.r(x0, y0 + 11, 4, 1, '#1c1c24')
            g.r(x0, y0 + 12, 4, 3, c['skin'])
        else:
            g.r(x0, y0, 4, 11, c['shirt'] if x0 == lx else c['shirt_sh'])
            g.r(x0, y0 + 10, 4, 1, c['shirt_sh'])
            g.r(x0, y0 + 11, 4, 3, c['skin'])


def head_front(g, c, b):
    y = 9 + b
    s = c['skin']
    wide = c['name'] == 'francisco'
    hx, hw = (22, 20) if wide else (23, 18)
    if c['hair_style'] == 'curly_long':
        curls(g, 19, 25, y + 4, y + 30, c['hair'], c['hair_hi'])
        curls(g, 39, 45, y + 4, y + 30, c['hair'], c['hair_hi'])
        g.r(22, y + 2, 20, 8, c['hair'])
    g.r(29, y + 19, 6, 3, c['skin_sh'])                # neck
    g.r(hx, y + 2, hw, 17, s)                          # skull
    g.r(hx + 2, y, hw - 4, 2, s)
    g.r(hx + 1, y + 19, hw - 2, 1, s)
    g.r(hx + 2, y + 20, hw - 4, 1, s)
    g.r(hx + hw - 2, y + 4, 2, 14, c['skin_sh'])       # cheek shade
    g.r(hx - 2, y + 9, 2, 5, s); g.r(hx + hw, y + 9, 2, 5, c['skin_sh'])  # ears
    # eyes and brows
    ey = y + 11
    for ex in (26, 36):
        if c['eyes_lidded']:
            g.r(ex, ey, 2, 1, c['skin_sh'])
            g.r(ex, ey + 1, 2, 1, '#241a20')
        else:
            g.r(ex, ey, 2, 2, '#241a20')
            g.px(ex, ey, '#ffffff')
        g.r(ex - 1, ey - 2, 4, 1, c['hair'])
    g.r(31, y + 14, 2, 1, c['skin_sh'])               # nose
    if c['blush']:
        g.r(24, y + 14, 2, 1, c['blush']); g.r(38, y + 14, 2, 1, c['blush'])
    g.r(30, y + 17, 4, 1, c['lip'])                    # mouth
    if c['name'] == 'gilvan':
        g.r(31, y + 17, 3, 1, '#f3e9e2')               # smile
    # facial hair
    if c['beard'] == 'full':
        bc = c['beard_c']
        g.r(hx, y + 7, 2, 10, bc); g.r(hx + hw - 2, y + 7, 2, 10, bc)
        g.r(hx + 1, y + 15, hw - 2, 5, bc)
        g.r(hx + 3, y + 20, hw - 6, 2, bc)
        g.r(28, y + 16, 8, 1, bc)
        g.r(30, y + 17, 4, 1, c['lip']); g.r(31, y + 17, 3, 1, '#f3e9e2')
        g.r(30, y + 18, 4, 1, c['skin_sh'])
    elif c['beard'] == 'goatee':
        bc = c['beard_c']
        g.r(28, y + 16, 8, 1, bc); g.px(27, y + 17, bc); g.px(36, y + 17, bc)
        g.r(30, y + 19, 4, 2, bc); g.r(29, y + 20, 6, 1, bc)
    # hair / hat
    hc, hh = c['hair'], c['hair_hi']
    if c['hair_style'] == 'short':
        g.r(hx, y - 2, hw, 5, hc)
        for xx in (25, 28, 31, 34, 37):
            g.r(xx, y - 3, 2, 1, hc)
        g.r(hx - 1, y + 2, 3, 6, hc); g.r(hx + hw - 2, y + 2, 3, 6, hc)
        g.r(hx + 2, y + 3, hw - 4, 1, hc)
        for xx in (26, 30, 34): g.px(xx, y - 1, hh)
    elif c['hair_style'] == 'fade':
        g.r(hx, y - 2, hw, 5, hc)
        for xx in range(hx + 1, hx + hw - 1, 3): g.r(xx, y - 3, 2, 1, hc)
        for xx in (hx + 3, hx + 8, hx + 13): g.px(xx, y - 1, hh)
        g.r(hx + 3, y + 3, hw - 9, 1, hc)
        g.r(hx - 1, y + 2, 2, 7, '#5c4130'); g.r(hx + hw - 1, y + 2, 2, 7, '#5c4130')
        if c.get('earbud'): g.r(hx - 2, y + 10, 2, 2, '#ffffff')
    elif c['hair_style'] == 'receding':
        g.r(hx + 1, y - 2, hw - 2, 4, hc)
        for xx in range(hx + 3, hx + hw - 3, 3): g.r(xx, y - 3, 2, 1, hc)
        g.r(hx + 6, y + 2, hw - 12, 1, hc)
        g.r(hx - 1, y + 1, 3, 10, hc); g.r(hx + hw - 2, y + 1, 3, 10, hc)
        for xx in (hx + 4, hx + 9, hx + 14): g.px(xx, y - 1, hh)
    elif c['hair_style'] == 'curly_long':
        g.r(hx - 2, y + 4, 3, 16, hc); g.r(hx + hw - 1, y + 4, 3, 16, hc)
        for yy in range(y + 5, y + 20, 2):
            g.px(hx - 1, yy, hh); g.px(hx + hw, yy + 1, hh)
    if c['hat']:
        g.r(25, y - 3, 14, 7, '#1c1c24')
        g.r(26, y - 4, 12, 1, '#1c1c24')
        g.r(19, y + 4, 26, 3, '#1c1c24')
        g.r(19, y + 4, 26, 1, '#3a3a48')
        g.r(25, y + 3, 14, 1, '#2c2c38')
        g.r(30, y - 2, 4, 4, '#e6e6ea'); g.r(31, y - 1, 2, 2, '#7a7a86')
    if c['glasses']:
        for gx in (24, 34):
            g.r(gx, y + 10, 6, 4, '#d6e6ee')
            g.px(gx, y + 10, '#f5fbfd')
        for ex in (26, 36):
            g.r(ex, y + 11, 2, 2, '#241a20'); g.px(ex, y + 11, '#ffffff')
        g.r(30, y + 11, 4, 1, '#c9a96b')
        g.r(22, y + 11, 2, 1, '#c9a96b'); g.r(40, y + 11, 2, 1, '#c9a96b')
        g.r(25, y + 9, 4, 1, c['hair']); g.r(35, y + 9, 4, 1, c['hair'])


def head_back(g, c, b):
    y = 9 + b
    wide = c['name'] == 'francisco'
    hx, hw = (22, 20) if wide else (23, 18)
    hc, hh = c['hair'], c['hair_hi']
    g.r(29, y + 19, 6, 3, c['skin_sh'])
    g.r(hx, y + 2, hw, 17, c['skin'])
    g.r(hx + 2, y, hw - 4, 2, c['skin'])
    g.r(hx + 1, y + 19, hw - 2, 2, c['skin'])
    g.r(hx - 2, y + 9, 2, 5, c['skin']); g.r(hx + hw, y + 9, 2, 5, c['skin_sh'])
    if c['hair_style'] == 'short':
        g.r(hx - 1, y - 2, hw + 2, 17, hc)
        for xx in (25, 28, 31, 34, 37): g.r(xx, y - 3, 2, 1, hc)
        for xx, yy in ((26, y + 2), (32, y + 5), (36, y + 1), (29, y + 9), (34, y + 11)): g.px(xx, yy, hh)
        if c['beard']:
            g.r(hx, y + 15, 2, 4, c['beard_c']); g.r(hx + hw - 2, y + 15, 2, 4, c['beard_c'])
    elif c['hair_style'] == 'fade':
        g.r(hx - 1, y - 2, hw + 2, 10, hc)
        for xx in range(hx + 1, hx + hw - 1, 3): g.r(xx, y - 3, 2, 1, hc)
        g.r(hx - 1, y + 8, hw + 2, 6, '#5c4130')
        for xx, yy in ((hx + 4, y), (hx + 11, y + 3), (hx + 15, y + 1)): g.px(xx, yy, hh)
    elif c['hair_style'] == 'receding':
        g.r(hx - 1, y - 2, hw + 2, 16, hc)
        for xx in range(hx + 2, hx + hw - 2, 3): g.r(xx, y - 3, 2, 1, hc)
        for xx, yy in ((hx + 4, y + 2), (hx + 10, y + 6), (hx + 15, y + 1), (hx + 7, y + 10)): g.px(xx, yy, hh)
    elif c['hair_style'] == 'curly_long':
        curls(g, 18, 46, y + 3, y + 29, hc, hh)
    if c['hat']:
        g.r(25, y - 3, 14, 7, '#1c1c24'); g.r(26, y - 4, 12, 1, '#1c1c24')
        g.r(19, y + 4, 26, 3, '#1c1c24'); g.r(19, y + 4, 26, 1, '#3a3a48')
    if c['glasses']:
        g.r(hx - 1, y + 11, 2, 1, '#c9a96b'); g.r(hx + hw - 1, y + 11, 2, 1, '#c9a96b')


def side(g, c, f):
    """Left-facing profile."""
    b = BOB[f]
    s, ssh = c['skin'], c['skin_sh']
    hc, hh = c['hair'], c['hair_hi']
    y = 9 + b
    if c['hair_style'] == 'curly_long':
        curls(g, 31, 45, y + 3, y + 29, hc, hh)
    # back arm (behind body)
    sw = [0, -2, 0, 2][f]
    legs_side(g, c, f)
    # torso
    g.r(27, 31 + b, 11, 14 - b, c['shirt'])
    g.r(35, 32 + b, 3, 13 - b, c['shirt_sh'])
    g.r(27, 31 + b, 11, 1, c['shirt_hi'])
    if c['shirt_style'] == 'button_dots':
        for yy in range(31 + b, 45):
            for xx in range(27, 38):
                if xx % 4 == 1 and yy % 4 == 2: g.px(xx, yy, '#8e9aa6')
    if c['shirt_style'] == 'jacket':
        g.r(27, 31 + b, 2, 14 - b, '#f2f2f2')
        for yy in range(32 + b, 45, 2): g.r(27, yy, 2, 1, '#1c1c24')
        g.r(29, 31 + b, 1, 14 - b, '#c9ccd6')
        g.r(30, 30 + b, 7, 3, '#c9ccd6')
        for px_, py_ in ((32, 36), (34, 38), (31, 41), (36, 42)): g.px(px_, py_ + b, '#cbbfd6')
        g.r(26, 38 + b, 2, 3, '#4a2a18')
    else:
        g.r(27, 31 + b, 3, 3, c['shirt_hi'])
    # neck + head
    g.r(29, 28 + b, 5, 3, ssh)
    hx = 24
    g.r(hx, y + 2, 16, 17, s)
    g.r(hx + 2, y, 12, 2, s)
    g.r(hx + 1, y + 19, 12, 1, s)
    g.r(hx + 2, y + 20, 9, 1, s)
    g.r(hx - 1, y + 12, 1, 3, s)        # nose
    g.r(hx + 9, y + 9, 3, 5, ssh)       # ear
    ey = y + 11
    if c['eyes_lidded']:
        g.r(hx + 2, ey, 2, 1, ssh); g.r(hx + 2, ey + 1, 2, 1, '#241a20')
    else:
        g.r(hx + 2, ey, 2, 2, '#241a20'); g.px(hx + 2, ey, '#ffffff')
    g.r(hx + 1, ey - 2, 4, 1, hc)
    g.r(hx, y + 17, 3, 1, c['lip'])
    if c['blush']: g.r(hx + 4, y + 14, 2, 1, c['blush'])
    if c['beard'] == 'full':
        bc = c['beard_c']
        g.r(hx, y + 15, 12, 5, bc); g.r(hx + 2, y + 20, 9, 2, bc); g.r(hx + 8, y + 7, 3, 9, bc)
        g.r(hx, y + 16, 3, 1, bc); g.r(hx, y + 17, 3, 1, c['lip'])
    elif c['beard'] == 'goatee':
        bc = c['beard_c']
        g.r(hx, y + 16, 4, 1, bc); g.r(hx, y + 19, 3, 2, bc)
    if c['hair_style'] == 'short':
        g.r(hx + 1, y - 2, 16, 5, hc); g.r(hx + 8, y + 2, 9, 12, hc)
        for xx in (26, 29, 32, 35, 38): g.r(xx, y - 3, 2, 1, hc)
        g.px(30, y - 1, hh); g.px(35, y + 3, hh)
    elif c['hair_style'] == 'fade':
        g.r(hx + 1, y - 2, 16, 5, hc); g.r(hx + 9, y + 2, 8, 5, hc); g.r(hx + 10, y + 7, 7, 6, '#5c4130')
        for xx in (hx + 3, hx + 6, hx + 9, hx + 12): g.r(xx, y - 3, 2, 1, hc)
        if c.get('earbud'): g.r(hx + 9, y + 10, 2, 2, '#ffffff')
    elif c['hair_style'] == 'receding':
        g.r(hx + 3, y - 2, 14, 4, hc); g.r(hx + 8, y + 1, 9, 10, hc)
        for xx in (hx + 4, hx + 7, hx + 10, hx + 13): g.r(xx, y - 3, 2, 1, hc)
        g.px(33, y + 2, hh); g.px(hx + 6, y - 1, hh)
    elif c['hair_style'] == 'curly_long':
        g.r(hx + 8, y + 4, 4, 24, hc)
        for yy in range(y + 5, y + 28, 2): g.px(hx + 9 + (yy % 4) // 2, yy, hh)
    if c['hat']:
        g.r(hx + 1, y - 3, 15, 7, '#1c1c24'); g.r(hx + 2, y - 4, 13, 1, '#1c1c24')
        g.r(hx - 5, y + 4, 24, 3, '#1c1c24'); g.r(hx - 5, y + 4, 24, 1, '#3a3a48')
        g.r(hx + 1, y + 3, 15, 1, '#2c2c38')
    if c['glasses']:
        g.r(hx, y + 10, 5, 4, '#d6e6ee'); g.r(hx + 2, ey, 2, 2, '#241a20'); g.px(hx + 2, ey, '#ffffff')
        g.r(hx + 5, y + 11, 5, 1, '#c9a96b')
    # front arm swings over the body
    ax = 30 + sw
    y0 = 32 + b
    if c['shirt_style'] == 'button_rolled':
        g.r(ax, y0, 4, 7, c['shirt']); g.r(ax, y0 + 6, 4, 2, c['shirt_hi']); g.r(ax, y0 + 8, 4, 7, s)
    elif c['shirt_style'] == 'tee':
        g.r(ax, y0, 4, 5, c['shirt_sh']); g.r(ax, y0 + 5, 4, 10, s); g.r(ax, y0 + 11, 4, 1, '#dfe3e8')
    elif c['shirt_style'] == 'jacket':
        g.r(ax, y0, 4, 10, c['shirt']); g.px(ax + 1, y0 + 4, '#cbbfd6')
        g.r(ax, y0 + 10, 4, 1, '#f2f2f2'); g.r(ax, y0 + 11, 4, 1, '#1c1c24'); g.r(ax, y0 + 12, 4, 3, s)
    else:
        g.r(ax, y0, 4, 11, c['shirt_sh']); g.r(ax, y0 + 11, 4, 3, s)


def front(g, c, f, back=False):
    b = BOB[f]
    legs_front(g, c, f, back)
    if back:
        arms_front(g, c, f, b)
        torso_front(g, c, b, back=True)
        head_back(g, c, b)
    else:
        torso_front(g, c, b)
        arms_front(g, c, f, b)
        head_front(g, c, b)


def sheet(c):
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    for f in range(4):
        g = Grid(); front(g, c, f); g.outline(); im.paste(g.image(), (f * 128, 0))
        g = Grid(); side(g, c, f); g.outline(); im.paste(g.image(), (f * 128, 128))
        im.paste(g.mirrored().image(), (f * 128, 256))
        g = Grid(); front(g, c, f, back=True); g.outline(); im.paste(g.image(), (f * 128, 384))
    return im


if __name__ == '__main__':
    out = sys.argv[1]
    for name, c in (('gilvan', GILVAN), ('watla', WATLA), ('francisco', FRANCISCO), ('jardeson', JARDESON)):
        c['name'] = name
        im = sheet(c)
        im.save(f'{out}/{name}-spritesheet-128.png')
        im.save(f'{out}/{name}-128.webp', lossless=True)
        print('saved', name)
