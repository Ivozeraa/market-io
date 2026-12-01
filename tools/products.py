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


def chocolate(g):
    g.r(20, 18, 24, 38, '#6a3fa0'); g.r(40, 18, 4, 38, '#4e2d7a')
    g.r(20, 14, 24, 6, '#d9b44a'); g.r(20, 14, 24, 1, '#f5dc8a')
    for x in (21, 30): 
        for y in (20, 27):
            g.r(x, y, 8, 6, '#5b3324'); g.r(x, y, 8, 1, '#8a5a3e'); g.r(x + 7, y, 1, 6, '#3e2218')
    g.r(20, 34, 24, 3, '#d9b44a'); g.r(23, 40, 16, 8, '#ffffff'); g.r(25, 42, 12, 4, '#c2407a')
    g.r(22, 50, 18, 2, '#9c7ad6')


def jujuba(g):
    g.r(18, 18, 28, 38, '#f4e6f0'); g.r(42, 18, 4, 38, '#dcc8d8')
    for i in range(14):
        g.px(18 + (i % 2), 12 + i // 2, None)
    g.r(18, 12, 28, 6, '#f48aa8'); 
    for x in range(18, 46, 4): g.r(x, 11, 2, 1, '#f48aa8')
    cols = ['#e04848', '#ffd65c', '#7fd39b', '#3ea0e6', '#f08a24', '#c2407a']
    k = 0
    for y in range(22, 52, 6):
        for x in range(21 + (y // 6) % 2 * 2, 42, 6):
            g.r(x, y, 4, 4, cols[k % 6]); g.px(x, y, '#ffffff'); k += 1
    g.r(24, 46, 16, 6, '#f48aa8'); g.r(26, 48, 12, 2, '#ffffff')


def biscoito(g):
    g.r(8, 28, 48, 26, '#2f6fd6'); g.r(8, 28, 48, 2, '#6aa2f0'); g.r(52, 28, 4, 26, '#2556aa')
    for x in range(8, 56, 3): g.px(x, 27, '#2f6fd6'); g.px(x + 1, 54, '#2556aa')
    g.r(12, 33, 30, 16, '#dceaff')
    for i, x in enumerate((13, 23, 33)):
        g.r(x, 35, 9, 12, '#5b3324'); g.r(x, 40, 9, 2, '#fff4e0'); g.px(x + 2, 37, '#8a5a3e'); g.px(x + 6, 44, '#8a5a3e')
    g.r(44, 34, 9, 3, '#ffd65c'); g.r(44, 39, 7, 2, '#ffffff'); g.r(44, 43, 9, 2, '#ffffff')


def chips(g):
    g.r(18, 16, 28, 40, '#ffd65c'); g.r(42, 16, 4, 40, '#e0b43a')
    for x in range(18, 46, 3): g.r(x, 14, 2, 2, '#e04848'); g.r(x + 1, 56, 2, 1, '#c33333')
    g.r(18, 16, 28, 4, '#e04848'); g.r(18, 50, 28, 4, '#e04848')
    g.r(24, 26, 16, 12, '#f5c96a'); g.r(26, 24, 12, 2, '#f5c96a'); g.r(26, 38, 12, 2, '#f5c96a')
    g.px(28, 29, '#d9a23a'); g.px(34, 32, '#d9a23a'); g.px(30, 35, '#d9a23a')
    g.r(22, 42, 20, 5, '#e04848'); g.r(24, 43, 16, 3, '#ffffff')


def refri(g):
    g.r(28, 8, 8, 4, '#e04848'); g.r(28, 8, 8, 1, '#ff8a7a')
    g.r(29, 12, 6, 5, '#4a2a22'); g.r(27, 17, 10, 4, '#4a2a22'); g.r(25, 21, 14, 35, '#3a1f1a')
    g.r(26, 22, 2, 30, '#6b3a2e')
    g.r(25, 30, 14, 11, '#e04848'); g.r(25, 30, 14, 1, '#ff8a7a')
    g.r(27, 34, 10, 2, '#ffffff'); g.r(29, 36, 6, 1, '#ffffff')
    g.r(25, 52, 4, 4, '#2a1612'); g.r(35, 52, 4, 4, '#2a1612')


def coxinha(g):
    g.r(8, 48, 48, 8, '#f4ece0'); g.r(8, 48, 48, 2, '#ffffff'); g.r(52, 48, 4, 8, '#d8cfc0')
    shape = [2, 4, 4, 6, 6, 8, 8, 10, 10, 12, 12, 12, 14, 14, 14, 14, 14, 12, 12, 10]  # teardrop, narrow top
    for x0, top in ((9, 30), (35, 30), (22, 24)):
        for i, w in enumerate(shape):
            x = x0 + 8 - w // 2
            g.r(x - 1, top + i, w + 2, 1, '#7a4a1e')            # crust outline keeps the pieces apart
            g.r(x, top + i, w, 1, '#e3a04a' if i < 17 else '#c9822e')
        g.r(x0 + 6, top + 6, 2, 3, '#f6c77e'); g.px(x0 + 10, top + 13, '#b8722a'); g.px(x0 + 4, top + 15, '#b8722a')


def paodequeijo(g):
    g.r(10, 46, 44, 10, '#c98d55'); g.r(10, 46, 44, 2, '#e9b97a'); g.r(50, 46, 4, 10, '#a86f3d')
    for x, y in ((11, 34), (25, 34), (39, 34), (18, 23), (32, 23), (25, 12)):
        g.r(x + 2, y, 10, 13, '#a8782e'); g.r(x, y + 2, 14, 9, '#a8782e')        # rim
        g.r(x + 3, y + 1, 8, 11, '#f2cf7a'); g.r(x + 1, y + 3, 12, 7, '#f2cf7a')
        g.r(x + 3, y + 3, 4, 3, '#fff0c0'); g.r(x + 8, y + 8, 3, 2, '#d9a64a')


# ---------------- Farmácia ----------------
def vitamina(g):
    g.r(22, 12, 20, 8, '#f6f6f6'); g.r(22, 12, 20, 2, '#ffffff'); g.r(38, 12, 4, 8, '#d6d6d6')
    for x in range(23, 41, 3): g.r(x, 14, 1, 6, '#d0d0d0')
    g.r(20, 20, 24, 36, '#f08a24'); g.r(40, 20, 4, 36, '#c66a14'); g.r(22, 22, 2, 30, '#f7b066')
    g.r(20, 28, 24, 20, '#ffffff'); g.r(40, 28, 4, 20, '#e4e4e4')
    g.r(26, 31, 10, 2, '#f08a24'); g.r(25, 33, 2, 8, '#f08a24'); g.r(26, 41, 10, 2, '#f08a24')   # "C"
    g.r(37, 35, 2, 2, '#e04848'); g.r(23, 45, 14, 1, '#9aa1ab')


def protetor(g):
    g.r(18, 10, 28, 6, '#2f6fd6'); g.r(18, 10, 28, 1, '#6aa2f0')
    g.r(16, 16, 32, 40, '#ffd65c'); g.r(44, 16, 4, 40, '#e0b43a'); g.r(18, 18, 2, 34, '#fff0a8')
    g.r(16, 42, 32, 14, '#f08a24'); g.r(44, 42, 4, 14, '#c66a14')
    g.r(27, 23, 10, 10, '#f08a24'); g.r(29, 21, 6, 14, '#f08a24'); g.r(25, 25, 14, 6, '#f08a24'); g.r(29, 25, 6, 6, '#ffd65c')
    g.r(20, 46, 18, 2, '#ffffff'); g.r(20, 50, 10, 2, '#ffffff'); g.r(36, 49, 8, 4, '#ffffff')


def shampoo(g):
    g.r(30, 6, 4, 8, '#26262f'); g.r(30, 6, 12, 3, '#26262f'); g.r(39, 9, 3, 3, '#26262f')
    g.r(27, 13, 10, 5, '#f6f6f6')
    g.r(21, 18, 22, 38, '#3fb3a8'); g.r(39, 18, 4, 38, '#2c8a80'); g.r(23, 20, 2, 32, '#7fd6cc')
    g.r(21, 30, 22, 16, '#ffffff'); g.r(39, 30, 4, 16, '#e4e4e4')
    g.r(25, 33, 12, 2, '#3fb3a8'); g.r(25, 37, 8, 2, '#9aa1ab'); g.r(25, 41, 10, 2, '#9aa1ab')


def curativo(g):
    g.r(10, 18, 44, 38, '#e9f1fb'); g.r(10, 18, 44, 2, '#ffffff'); g.r(50, 18, 4, 38, '#c6d4e6')
    g.r(10, 18, 44, 8, '#e04848'); g.r(14, 20, 12, 4, '#ffffff')
    g.r(16, 32, 32, 12, '#e9b98a'); g.r(16, 32, 32, 2, '#f6d4ac'); g.r(26, 34, 12, 8, '#f6e0c4')
    for x in (18, 22, 42, 46):
        g.px(x, 36, '#c7955f'); g.px(x, 40, '#c7955f')
    g.r(14, 48, 20, 2, '#9aa1ab'); g.r(14, 51, 12, 2, '#9aa1ab')


def alcoolgel(g):
    g.r(29, 6, 4, 8, '#2f6fd6'); g.r(29, 6, 11, 3, '#2f6fd6'); g.r(37, 9, 3, 3, '#2f6fd6')
    g.r(26, 13, 10, 5, '#2f6fd6')
    g.r(20, 18, 22, 38, '#d6ecfb'); g.r(38, 18, 4, 38, '#acd2ec')
    g.r(22, 30, 18, 24, '#5aaef0'); g.r(22, 30, 18, 2, '#8fcaf6'); g.r(24, 34, 2, 2, '#ffffff'); g.r(33, 44, 2, 2, '#ffffff')
    g.r(20, 22, 22, 6, '#ffffff'); g.r(24, 24, 12, 2, '#2f6fd6')


def pastadente(g):
    g.r(6, 30, 40, 16, '#f6f6f6'); g.r(6, 30, 40, 2, '#ffffff'); g.r(6, 44, 40, 2, '#d6d6d6')
    g.r(46, 32, 6, 12, '#e04848'); g.r(52, 34, 6, 8, '#e04848'); g.r(56, 35, 2, 6, '#ff8a7a')
    g.r(4, 31, 3, 14, '#d6d6d6')
    g.r(12, 33, 24, 10, '#e04848'); g.r(14, 35, 10, 2, '#ffffff'); g.r(14, 39, 16, 2, '#2f6fd6')
    g.r(36, 34, 8, 8, '#2f6fd6')


def sabonete(g):
    for (x, y, col, sh) in ((8, 34, '#f5a6c4', '#d07a9c'), (30, 34, '#9ad88f', '#6fb064'), (19, 18, '#9cc7f4', '#6d9ed4')):
        g.r(x + 2, y, 22, 18, col); g.r(x, y + 2, 26, 14, col); g.r(x + 2, y + 15, 22, 3, sh)
        g.r(x + 5, y + 4, 8, 3, '#ffffff'); g.r(x + 6, y + 9, 14, 2, sh)


# ---------------- Pet shop ----------------
def racao(g):
    g.r(12, 10, 40, 46, '#c66a14'); g.r(48, 10, 4, 46, '#9c5210'); g.r(12, 10, 40, 5, '#e08a2c')
    for x in range(12, 52, 4): g.r(x, 8, 2, 2, '#c66a14')
    g.r(16, 22, 32, 24, '#fff4e0'); g.r(44, 22, 4, 24, '#e8d8bc')
    g.r(22, 30, 6, 6, '#5b3324'); g.r(30, 27, 5, 5, '#5b3324'); g.r(36, 30, 6, 6, '#5b3324'); g.r(26, 36, 12, 8, '#5b3324')   # paw
    g.r(16, 49, 24, 3, '#ffd65c')


def areia(g):
    g.r(12, 16, 40, 40, '#9aa1ab'); g.r(48, 16, 4, 40, '#7a818c'); g.r(12, 16, 40, 4, '#c2c7cf')
    g.r(24, 8, 16, 8, '#5b6170'); g.r(26, 10, 12, 2, '#7a818c')     # handle
    g.r(18, 26, 28, 20, '#ffffff'); g.r(42, 26, 4, 20, '#e4e4e4')
    g.r(24, 30, 4, 4, '#f08a24'); g.r(36, 30, 4, 4, '#f08a24'); g.r(24, 33, 16, 9, '#f08a24')   # cat face
    g.r(27, 36, 2, 2, '#26262f'); g.r(35, 36, 2, 2, '#26262f'); g.r(31, 39, 2, 1, '#26262f')


def petisco(g):
    g.r(16, 12, 32, 44, '#7c4dd6'); g.r(44, 12, 4, 44, '#5d36a8'); g.r(16, 12, 32, 4, '#9d76ea')
    for x in range(16, 48, 3): g.px(x, 11, '#7c4dd6')
    g.r(20, 28, 24, 18, '#efe3ff')
    g.r(24, 33, 16, 8, '#e3b37a'); g.r(21, 31, 6, 6, '#e3b37a'); g.r(21, 38, 6, 6, '#e3b37a'); g.r(37, 31, 6, 6, '#e3b37a'); g.r(37, 38, 6, 6, '#e3b37a')
    g.r(26, 35, 12, 2, '#f6d4a6'); g.r(20, 49, 18, 3, '#ffd65c')


def bolinha(g):
    for (cx, cy, r) in ((22, 40, 13), (42, 42, 11), (32, 22, 10)):
        for y in range(-r, r + 1):
            w = int((r * r - y * y) ** .5)
            g.r(cx - w, cy + y, 2 * w + 1, 1, '#c8e04a')
        g.r(cx - r + 3, cy - 2, 2 * r - 5, 2, '#ffffff')
        g.r(cx - r // 2, cy - r // 2, 3, 3, '#e6f59a')


def shampoopet(g):
    g.r(26, 8, 12, 8, '#e04848'); g.r(26, 8, 12, 2, '#ff8a7a')
    g.r(20, 16, 24, 40, '#f5a6c4'); g.r(40, 16, 4, 40, '#d07a9c'); g.r(22, 18, 2, 34, '#fcd0e0')
    g.r(20, 26, 24, 20, '#ffffff'); g.r(40, 26, 4, 20, '#e4e4e4')
    g.r(25, 33, 4, 4, '#c2407a'); g.r(30, 30, 4, 4, '#c2407a'); g.r(35, 33, 4, 4, '#c2407a'); g.r(27, 37, 10, 6, '#c2407a')


def sache(g):
    for (x, y, col, sh) in ((8, 26, '#3ea0e6', '#2a78b4'), (24, 20, '#7fd39b', '#4f9e66'), (40, 26, '#f08a24', '#c66a14')):
        g.r(x, y, 16, 30, col); g.r(x + 12, y, 4, 30, sh)
        for k in range(x, x + 16, 2): g.px(k, y - 1, col)
        g.r(x + 3, y + 10, 10, 8, '#ffffff'); g.r(x + 5, y + 12, 6, 4, '#e3b37a')


def tapete(g):
    g.r(8, 16, 48, 40, '#8fd0f2'); g.r(52, 16, 4, 40, '#5fa9cf'); g.r(8, 16, 48, 4, '#c3e8fa')
    g.r(14, 24, 36, 26, '#ffffff'); g.r(46, 24, 4, 26, '#e4e4e4')
    for y in range(28, 48, 6):
        g.r(18, y, 28, 2, '#c3e8fa')
    g.r(26, 32, 12, 8, '#7fd39b'); g.r(30, 30, 4, 12, '#7fd39b')


SHEETS = {
    'products-gym-128': [whey, creatina, pretreino, barra, coqueteleira, squeeze, halter],
    'products-tech-128': [pendrive, sdcard, ssd, ram, hdmi, mouse, teclado],
    'products-snack-128': [chocolate, jujuba, biscoito, chips, refri, coxinha, paodequeijo],
    'products-pharma-128': [vitamina, protetor, shampoo, curativo, alcoolgel, pastadente, sabonete],
    'products-pet-128': [racao, areia, petisco, bolinha, shampoopet, sache, tapete],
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
