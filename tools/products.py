"""Product sheets (4x2 cells of 128x128) for the gym and tech stores.
Drawn on a 64x64 grid per cell, outlined, scaled 2x. Usage: python3 products.py <out_dir>
"""
import sys, math
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from chars import Grid


def tub(g, x0, x1, top, lid_h, body, body_sh, lid, lid_hi):
    g.r(x0, top + lid_h, x1 - x0, 56 - top - lid_h, body)
    g.r(x1 - 4, top + lid_h, 4, 56 - top - lid_h, body_sh)
    g.r(x0 - 1, top, x1 - x0 + 2, lid_h, lid)
    g.r(x0 - 1, top, x1 - x0 + 2, 1, lid_hi)
    g.r(x0 + 2, top + lid_h, 2, 56 - top - lid_h - 2, '#ffffff40'.replace('40', '') if False else None)


def whey(g):
    tub(g, 17, 47, 16, 7, '#26262f', '#17171e', '#e04848', '#ff8a7a')
    g.r(19, 24, 2, 30, '#3a3a46')
    g.r(17, 30, 30, 17, '#f4f1ea'); g.r(43, 30, 4, 17, '#d7d2c6')
    g.r(17, 32, 30, 3, '#e04848')
    # big "W"
    for i, (x, y) in enumerate([(22, 37), (23, 40), (24, 43), (26, 41), (28, 38), (30, 41), (32, 43), (33, 40), (34, 37)]):
        g.r(x, y, 2, 2, '#26262f')
    g.r(37, 38, 6, 2, '#e04848'); g.r(37, 41, 6, 2, '#e04848')


def creatina(g):
    tub(g, 22, 42, 26, 6, '#eef2f6', '#c6ced8', '#2f6fd6', '#6aa2f0')
    g.r(24, 33, 2, 21, '#ffffff')
    g.r(22, 38, 20, 11, '#2f6fd6'); g.r(38, 38, 4, 11, '#2556aa')
    g.r(27, 40, 6, 2, '#ffffff'); g.r(26, 42, 2, 3, '#ffffff'); g.r(27, 45, 6, 2, '#ffffff')
    g.r(34, 43, 3, 1, '#ffffff')


def pretreino(g):
    tub(g, 20, 44, 21, 6, '#c2407a', '#922e5b', '#26262f', '#4a4a58')
    g.r(22, 28, 2, 26, '#e0709f')
    g.r(20, 33, 24, 15, '#26262f')
    bolt = [(33, 34), (32, 35), (31, 36), (30, 37), (29, 38), (29, 39), (30, 39), (31, 39), (32, 39), (32, 40), (31, 41), (30, 42), (29, 43), (28, 44), (33, 38), (34, 37), (34, 36), (35, 35), (33, 36), (32, 37), (31, 38), (30, 40), (31, 40)]
    for x, y in bolt: g.px(x, y, '#ffd65c')


def barra(g):
    def bar(y, x0, x1, wrap, wrap_sh, choco):
        g.r(x0 + 3, y, x1 - x0 - 6, 9, wrap)
        g.r(x0 + 3, y + 7, x1 - x0 - 6, 2, wrap_sh)
        for i in range(9):
            g.px(x0 + (i % 2), y + i, wrap); g.px(x0 + 1 + (i % 2), y + i, wrap); g.px(x0 + 2, y + i, wrap)
            g.px(x1 - 1 - (i % 2), y + i, wrap); g.px(x1 - 2 - (i % 2), y + i, wrap); g.px(x1 - 3, y + i, wrap)
        g.r(x0 + 8, y + 2, 14, 5, choco); g.r(x0 + 9, y + 3, 4, 1, '#a0674a')
        g.r(x1 - 16, y + 3, 8, 1, '#ffffff'); g.r(x1 - 16, y + 5, 5, 1, '#ffffff')
    bar(47, 9, 55, '#f08a24', '#c66a14', '#5b3324')
    bar(37, 12, 52, '#7c4dd6', '#5d36a8', '#5b3324')
    bar(27, 15, 49, '#3fb37a', '#2c8a5c', '#5b3324')


def coqueteleira(g):
    g.r(22, 24, 20, 32, '#cfeaf6'); g.r(38, 24, 4, 32, '#a9d3e6')
    g.r(22, 40, 20, 16, '#f2e6d6'); g.r(38, 40, 4, 16, '#d8c8b2')
    for y in (28, 32, 36): g.r(23, y, 3, 1, '#7fa9bd')
    g.r(24, 25, 2, 14, '#ffffff')
    g.r(21, 16, 22, 8, '#26262f'); g.r(21, 16, 22, 1, '#4a4a58')
    g.r(27, 11, 10, 5, '#26262f'); g.r(28, 11, 8, 1, '#4a4a58')
    g.r(36, 18, 4, 3, '#7fd39b')


def squeeze(g):
    g.r(23, 22, 18, 34, '#3ea0e6'); g.r(37, 22, 4, 34, '#2b7cba')
    g.r(24, 33, 16, 5, '#2b7cba'); g.r(23, 33, 1, 5, 'clear'); g.r(40, 33, 1, 5, 'clear')
    g.r(25, 23, 2, 9, '#8fd0f2'); g.r(25, 39, 2, 14, '#8fd0f2')
    g.r(26, 42, 12, 6, '#ffffff'); g.r(28, 44, 8, 2, '#3ea0e6')
    g.r(24, 15, 16, 7, '#26262f'); g.r(24, 15, 16, 1, '#4a4a58')
    g.r(30, 9, 4, 6, '#26262f'); g.r(30, 9, 4, 1, '#4a4a58')


def halter(g):
    g.r(14, 42, 36, 5, '#9aa1ab'); g.r(14, 42, 36, 1, '#d3d8df')
    for i in range(14, 50, 3): g.px(i, 45, '#7a818b')
    for x0 in (8, 48):
        g.r(x0, 33, 8, 23, '#33363d'); g.r(x0, 33, 8, 2, '#5a5f6a'); g.r(x0 + 1, 35, 2, 18, '#4a4f59')
    for x0 in (16, 45):
        g.r(x0, 37, 3, 15, '#4a4f59'); g.r(x0, 37, 3, 1, '#6e7480')


def pendrive(g):
    g.r(27, 10, 10, 12, '#c9ced6'); g.r(27, 10, 10, 1, '#eef1f5'); g.r(29, 13, 2, 2, '#4a4f59'); g.r(33, 13, 2, 2, '#4a4f59')
    g.r(24, 22, 16, 34, '#2f6fd6'); g.r(36, 22, 4, 34, '#2556aa'); g.r(25, 23, 2, 28, '#6aa2f0')
    g.r(28, 30, 8, 8, '#ffffff'); g.r(30, 32, 4, 4, '#2f6fd6')
    g.r(30, 48, 4, 4, '#1b3f80')


def sdcard(g):
    g.r(19, 16, 26, 40, '#2b2f3a'); g.r(39, 16, 6, 4, 'clear'); g.r(41, 20, 4, 2, 'clear')
    g.r(19, 16, 1, 40, '#4a5060')
    for x in range(22, 38, 3): g.r(x, 18, 2, 5, '#e2b33c')
    g.r(19, 28, 26, 20, '#e04848'); g.r(41, 28, 4, 20, '#b03535')
    g.r(23, 32, 5, 2, '#ffffff'); g.r(23, 34, 2, 2, '#ffffff'); g.r(23, 36, 5, 2, '#ffffff'); g.r(26, 38, 2, 2, '#ffffff'); g.r(23, 40, 5, 2, '#ffffff')
    g.r(30, 32, 2, 10, '#ffffff'); g.r(32, 32, 3, 2, '#ffffff'); g.r(32, 40, 3, 2, '#ffffff'); g.r(35, 34, 1, 6, '#ffffff')


def ssd(g):
    g.r(14, 18, 36, 38, '#5b6170'); g.r(46, 18, 4, 38, '#454a57'); g.r(14, 18, 36, 1, '#8a91a1')
    for x, y in ((16, 20), (46, 20), (16, 53), (46, 53)): g.r(x, y, 2, 2, '#9aa1ab')
    g.r(18, 25, 28, 22, '#1d1f27'); g.r(18, 25, 28, 6, '#ff7a2f')
    g.r(21, 35, 16, 2, '#ffffff'); g.r(21, 39, 10, 2, '#9aa1ab'); g.r(38, 34, 5, 8, '#ff7a2f')


def ram(g):
    g.r(6, 30, 52, 20, '#2f8f4e'); g.r(6, 30, 52, 1, '#5fc07e'); g.r(54, 30, 4, 20, '#246f3c')
    for x in (10, 21, 32, 43): g.r(x, 33, 9, 10, '#1d1f27'); g.r(x, 33, 9, 1, '#3a3d48')
    for x in range(8, 56, 2):
        if x not in (30, 31, 32): g.r(x, 50, 1, 5, '#e2b33c')
    g.r(6, 50, 52, 1, '#c99a2a'); g.r(8, 46, 30, 1, '#5fc07e')


def hdmi(g):
    cx, cy, r = 32, 40, 14
    for t in range(0, 360, 3):
        a = math.radians(t)
        for rr in (r - 1, r, r + 1):
            g.px(round(cx + rr * math.cos(a)), round(cy + rr * 0.8 * math.sin(a)), '#26262f')
    for t in range(0, 360, 4):
        a = math.radians(t)
        g.px(round(cx + (r - 5) * math.cos(a)), round(cy + (r - 5) * 0.8 * math.sin(a)), '#26262f')
    g.r(20, 18, 2, 12, '#26262f'); g.r(43, 18, 2, 12, '#26262f')
    for x0 in (16, 39):
        g.r(x0, 12, 10, 8, '#26262f'); g.r(x0, 12, 10, 1, '#4a4a58')
        g.r(x0 + 1, 7, 8, 5, '#c9ced6'); g.r(x0 + 2, 8, 6, 2, '#5b6170')


def mouse(g):
    g.r(31, 6, 2, 12, '#3a3d48')
    g.r(23, 18, 18, 38, '#f2f2f4'); g.r(25, 16, 14, 2, '#f2f2f4'); g.r(25, 56, 14, 0, None)
    g.r(23, 18, 2, 2, 'clear'); g.r(39, 18, 2, 2, 'clear'); g.r(23, 54, 2, 2, 'clear'); g.r(39, 54, 2, 2, 'clear')
    g.r(37, 20, 4, 34, '#c9ced6')
    g.r(31, 16, 2, 16, '#9aa1ab'); g.r(30, 21, 4, 6, '#3a3d48'); g.r(31, 22, 2, 1, '#7fd39b')
    g.r(24, 33, 17, 1, '#c9ced6'); g.r(26, 36, 2, 14, '#ffffff')


def teclado(g):
    g.r(5, 32, 54, 24, '#2d3140'); g.r(5, 32, 54, 2, '#4a5060'); g.r(5, 54, 54, 2, '#1d1f27')
    for row in range(4):
        y = 36 + row * 4
        off = row % 2
        for x in range(8 + off * 2, 54, 5):
            if row == 3 and 18 <= x <= 42: continue
            g.r(x, y, 4, 3, '#e7e9ef'); g.r(x, y + 2, 4, 1, '#b9bdc8')
    g.r(19, 48, 24, 3, '#e7e9ef'); g.r(19, 50, 24, 1, '#b9bdc8')
    g.r(50, 34, 6, 1, '#7fd39b')


SHEETS = {
    'products-gym-128': [whey, creatina, pretreino, barra, coqueteleira, squeeze, halter],
    'products-tech-128': [pendrive, sdcard, ssd, ram, hdmi, mouse, teclado],
}

if __name__ == '__main__':
    out = sys.argv[1]
    for name, fns in SHEETS.items():
        im = Image.new('RGBA', (512, 256), (0, 0, 0, 0))
        for i, fn in enumerate(fns):
            g = Grid(); fn(g); g.outline(); im.paste(g.image(), ((i % 4) * 128, (i // 4) * 128))
        im.save(f'{out}/{name}.webp', lossless=True)
        im.save(f'{out}/{name.replace("-128", "-spritesheet-128")}.png')
        print('saved', name)
