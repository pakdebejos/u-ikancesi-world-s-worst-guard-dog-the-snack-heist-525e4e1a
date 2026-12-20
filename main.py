#!/usr/bin/env python3
# The world's worst guard dog: a wordless kitchen snack heist cartoon.
# A proud golden guard dog enthusiastically helps a tiny raccoon thief.
# Pure standard library raster drawing; no third party image packages.
# The canvas is exactly one thousand twenty four pixels square.
# Every shape is built from ellipses, polygons, thick lines and curves.
# Faces and poses carry the joke, so there are no words or labels at all.
# The dog wears a little guard cap and collar badge for instant reading.
# The raccoon wears its natural mask and carries a bulging snack sack.
# Cookies, sausages, cheese and a donut make the counter raid unmistakable.
# Output is deterministic: the same variant always renders the same PNG.
import math, os, struct, zlib

W = H = 1024
VARIANT = "a"

def png_bytes(px):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))

class C:
    def __init__(self, bg):
        self.px = bytearray(bg * (W * H))
    def set(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i+3] = bytes(col)
    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, x0), min(W, x1)
        if x1 <= x0: return
        for y in range(max(0, y0), min(H, y1)):
            i = (y * W + x0) * 3
            self.px[i:i+(x1-x0)*3] = bytes(col) * (x1-x0)
    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        ca, sa = math.cos(rot), math.sin(rot)
        R = int(max(rx, ry)) + 2
        for y in range(int(cy-R), int(cy+R+1)):
            for x in range(int(cx-R), int(cx+R+1)):
                dx, dy = x-cx, y-cy
                u = dx*ca + dy*sa; v = -dx*sa + dy*ca
                if (u/rx)**2 + (v/ry)**2 <= 1:
                    self.set(x, y, col)
    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys))+1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                self.rect(int(xs[i]), y, int(xs[i+1])+1, y+1, col)
    def line(self, x1, y1, x2, y2, w, col):
        R = int(w/2) + 2
        dx, dy = x2-x1, y2-y1
        L2 = dx*dx + dy*dy or 1
        for y in range(int(min(y1, y2))-R, int(max(y1, y2))+R+1):
            for x in range(int(min(x1, x2))-R, int(max(x1, x2))+R+1):
                t = max(0.0, min(1.0, ((x-x1)*dx + (y-y1)*dy)/L2))
                if (x-(x1+t*dx))**2 + (y-(y1+t*dy))**2 <= (w/2)**2:
                    self.set(x, y, col)
    def curve(self, pts, w, col):
        if len(pts) == 3:
            (x1, y1), (cx, cy), (x2, y2) = pts
            prev = None
            for i in range(41):
                t = i/40
                x = (1-t)**2*x1 + 2*(1-t)*t*cx + t*t*x2
                y = (1-t)**2*y1 + 2*(1-t)*t*cy + t*t*y2
                if prev: self.line(prev[0], prev[1], x, y, w, col)
                prev = (x, y)
        else:
            for a, b in zip(pts, pts[1:]):
                self.line(a[0], a[1], b[0], b[1], w, col)
    def rrect(self, x0, y0, x1, y1, r, col):
        self.rect(x0+r, y0, x1-r, y1, col)
        self.rect(x0, y0+r, x1, y1-r, col)
        for cx, cy in ((x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)):
            self.ellipse(cx, cy, r, r, col)

# palette, chosen for warm kitchen contrast against the golden dog
WALL=(252,240,214); TILE=(196,228,218); TILE_L=(224,242,234)
FLOOR=(202,144,94); FLOOR_D=(178,120,74)
TEAL=(34,124,138); TEAL_D=(22,94,108); TEAL_L=(56,152,166)
WOOD=(222,172,104); WOOD_D=(188,132,70)
GOLD=(238,172,66); GOLD_D=(204,128,40); GOLD_L=(252,210,122); CREAM=(255,242,208)
WHITE=(255,253,246); INK=(44,34,28); PINK=(244,150,152); TONGUE=(240,112,132)
GREY=(138,144,152); GREY_D=(84,90,100); GREY_L=(206,212,218)
RED=(202,58,58); NAVY=(38,58,104); NAVY_D=(26,40,78); BADGE=(250,198,64)
COOKIE=(216,158,84); COOKIE_D=(150,96,44); CHOC=(92,54,32)
GLASS=(196,230,238); CHEESE=(250,196,64); SAUS=(196,84,72); SACK=(150,108,66); SACK_D=(116,80,44)

def sparkle(c, x, y, r, col=BADGE):
    c.poly([(x, y-r), (x+r//4, y-r//4), (x+r, y), (x+r//4, y+r//4),
            (x, y+r), (x-r//4, y+r//4), (x-r, y), (x-r//4, y-r//4)], col)

def heart(c, x, y, r, col=PINK):
    c.ellipse(x-r//2, y-r//4, r//2+2, r//2, col)
    c.ellipse(x+r//2, y-r//4, r//2+2, r//2, col)
    c.poly([(x-r, y), (x+r, y), (x, y+r)], col)

def cookie(c, x, y, r):
    c.ellipse(x, y+4, r, r, COOKIE_D)
    c.ellipse(x, y, r, r, COOKIE)
    for dx, dy in ((-0.4, -0.3), (0.25, -0.45), (0.45, 0.25), (-0.15, 0.4), (0.05, 0.0)):
        c.ellipse(x+dx*r, y+dy*r, max(4, r//6), max(4, r//6), CHOC)

def donut(c, x, y, r):
    c.ellipse(x, y+4, r, int(r*0.82), COOKIE_D)
    c.ellipse(x, y, r, int(r*0.82), COOKIE)
    c.ellipse(x, y-3, int(r*0.86), int(r*0.66), PINK)
    c.ellipse(x, y-2, int(r*0.34), int(r*0.28), COOKIE)
    for dx, dy, col in ((-0.5, -0.3, WHITE), (0.3, -0.45, BADGE), (0.55, 0.15, TEAL_L), (-0.25, 0.3, RED)):
        c.line(x+dx*r-7, y+dy*r, x+dx*r+7, y+dy*r+4, 6, col)

def cheese(c, x, y, s):
    c.poly([(x, y), (x+s, y-s//2), (x+s, y+s//3), (x, y+s//3)], CHEESE)
    c.poly([(x, y), (x+s, y-s//2), (x+s//2, y-s//4)], (252,214,104))
    for dx, dy, r in ((0.3, 0.05, 11), (0.65, -0.08, 9), (0.8, 0.14, 7)):
        c.ellipse(x+dx*s, y+dy*s, r, r, (226,164,44))

def sausages(c, x, y, s=1.0):
    # a dangling string of separate oval links, pinched between each pair
    links = [(0, 0, 0.9), (26, 38, 0.55), (62, 62, 0.15), (104, 66, -0.25), (140, 48, -0.7)]
    for dx, dy, rot in links:
        c.ellipse(x+dx*s, y+dy*s+4, int(30*s), int(17*s), (164,62,54), rot)
        c.ellipse(x+dx*s, y+dy*s, int(28*s), int(15*s), SAUS, rot)
        c.ellipse(x+dx*s-8*s, y+dy*s-6*s, int(11*s), int(5*s), (232,140,120), rot)

def jar(c, x, y, w=150, h=180):
    # open cookie jar, lid tipped off beside it, cookies visible inside
    c.rrect(x-w//2, y-h, x+w//2, y, 26, (168,212,224))
    c.rrect(x-w//2+10, y-h+12, x+w//2-10, y-10, 20, GLASS)
    cookie(c, x-32, y-52, 38); cookie(c, x+36, y-44, 34); cookie(c, x+2, y-96, 36)
    c.rrect(x-w//2-8, y-h-18, x+w//2+8, y-h+16, 14, (168,212,224))
    c.ellipse(x, y-h-2, w//2-6, 15, (120,92,58))
    c.ellipse(x-w//2-34, y-12, 42, 15, RED, 0.18)
    c.ellipse(x-w//2-34, y-20, 14, 9, RED)

def sack(c, x, y, s=1.0):
    # bulging burglar sack with snacks poking out of the top
    cookie(c, x-26*s, y-88*s, int(30*s))
    donut(c, x+34*s, y-84*s, int(32*s))
    c.ellipse(x, y, int(72*s), int(80*s), SACK_D)
    c.ellipse(x, y-6*s, int(66*s), int(74*s), SACK)
    c.poly([(x-34*s, y-66*s), (x+34*s, y-66*s), (x+16*s, y-96*s), (x-16*s, y-96*s)], SACK)
    c.line(x-34*s, y-64*s, x+34*s, y-64*s, int(13*s), SACK_D)
    c.ellipse(x-22*s, y+16*s, int(24*s), int(30*s), (168,126,80))
    c.curve([(x+30*s, y+30*s), (x+52*s, y+52*s), (x+34*s, y+72*s)], int(8*s), SACK_D)

def kitchen(c, counter_x=0, counter_y=548):
    # night window, moon, tiled backsplash: kitchen reads at a glance
    c.rrect(56, 56, 300, 300, 18, (120,84,50))
    c.rect(74, 74, 282, 282, (44,64,112))
    c.ellipse(224, 130, 34, 34, (252,240,190))
    c.ellipse(206, 120, 30, 30, (44,64,112))
    for sx, sy in ((112, 116), (152, 190), (248, 226), (104, 248)):
        sparkle(c, sx, sy, 11, WHITE)
    c.line(178, 74, 178, 282, 12, (120,84,50))
    c.line(74, 178, 282, 178, 12, (120,84,50))
    # shelf with plain jars, no labels anywhere
    c.rect(700, 168, 976, 186, WOOD_D)
    for jx, jh, col in ((748, 74, GLASS), (832, 96, (250,214,150)), (918, 66, (244,190,190))):
        c.rrect(jx-30, 168-jh, jx+30, 168, 12, col)
        c.rect(jx-34, 168-jh-14, jx+34, 168-jh+2, RED)
    # backsplash tiles behind the counter
    c.rect(counter_x, 330, W, counter_y, TILE)
    for x in range(counter_x, W, 86):
        c.rect(x, 330, x+5, counter_y, TILE_L)
    for y in range(330, counter_y, 72):
        c.rect(counter_x, y, W, y+5, TILE_L)
    # cabinets and counter top
    c.rect(counter_x, counter_y+38, W, 916, TEAL_D)
    c.rect(counter_x, counter_y+38, W, 916, TEAL)
    for x in range(counter_x+36, W-160, 212):
        c.rrect(x, counter_y+76, x+168, 872, 16, TEAL_L)
        c.rrect(x+12, counter_y+88, x+156, 860, 12, TEAL)
        c.ellipse(x+84, counter_y+112, 22, 10, BADGE)
    c.rect(counter_x-14, counter_y, W, counter_y+42, WOOD_D)
    c.rect(counter_x-14, counter_y, W, counter_y+30, WOOD)
    # floor boards
    c.rect(0, 916, W, H, FLOOR)
    for y in (952, 992):
        c.rect(0, y, W, y+6, FLOOR_D)
    c.ellipse(512, 958, 430, 52, (190,92,84))
    c.ellipse(512, 958, 356, 38, (222,164,96))

def dog_face(c, hx, hy, look=1, cap=True):
    # ears first, long and floppy, then the big dopey proud head
    c.ellipse(hx-118, hy+52, 46, 104, GOLD_D, 0.30)
    c.ellipse(hx+118, hy+52, 46, 104, GOLD_D, -0.30)
    c.ellipse(hx-110, hy+48, 30, 82, (222,148,52), 0.30)
    c.ellipse(hx+110, hy+48, 30, 82, (222,148,52), -0.30)
    c.ellipse(hx, hy, 132, 116, GOLD_D)
    c.ellipse(hx, hy-8, 122, 108, GOLD)
    if cap:
        # tilted guard cap with a plain gold badge, no lettering
        c.ellipse(hx-8, hy-96, 104, 52, NAVY_D, -0.10)
        c.ellipse(hx-8, hy-104, 96, 46, NAVY, -0.10)
        c.ellipse(hx+66, hy-74, 62, 18, NAVY_D, -0.10)
        c.ellipse(hx-8, hy-112, 17, 17, BADGE)
        sparkle(c, hx-8, hy-112, 11, WHITE)
    # muzzle, nose, huge open grin with tongue lolling out
    c.ellipse(hx, hy+56, 70, 50, CREAM)
    c.ellipse(hx, hy+34, 28, 20, INK)
    c.ellipse(hx-9, hy+27, 9, 6, (140,128,120))
    c.ellipse(hx, hy+82, 44, 30, (120,52,48))
    c.ellipse(hx+16, hy+104, 24, 34, TONGUE, -0.25)
    c.line(hx+18, hy+84, hx+22, hy+126, 5, (214,84,104))
    c.curve([(hx-44, hy+66), (hx-66, hy+62), (hx-78, hy+44)], 8, INK)
    c.curve([(hx+44, hy+66), (hx+66, hy+62), (hx+78, hy+44)], 8, INK)
    # wide delighted eyes glancing toward the raccoon, brows high
    for ex in (hx-52, hx+52):
        c.ellipse(ex, hy-26, 27, 31, WHITE)
        c.ellipse(ex+look*15, hy-20, 12, 14, INK)
        c.ellipse(ex+look*15+4, hy-26, 4, 4, WHITE)
    c.curve([(hx-82, hy-66), (hx-52, hy-80), (hx-24, hy-64)], 10, GOLD_D)
    c.curve([(hx+24, hy-64), (hx+52, hy-80), (hx+82, hy-66)], 10, GOLD_D)
    c.ellipse(hx-92, hy+38, 22, 14, PINK)
    c.ellipse(hx+92, hy+38, 22, 14, PINK)

def dog_front(c, bx, by, paw_l, paw_r, look=1):
    # wagging tail with motion arcs behind the body
    c.curve([(bx+120, by+120), (bx+250, by+90), (bx+286, by-30)], 52, GOLD_D)
    c.curve([(bx+120, by+120), (bx+250, by+90), (bx+286, by-30)], 36, GOLD)
    c.ellipse(bx+288, by-38, 30, 38, CREAM, -0.4)
    c.curve([(bx+252, by-118), (bx+322, by-84), (bx+330, by-14)], 9, GOLD_D)
    c.curve([(bx+286, by-132), (bx+356, by-92), (bx+362, by-22)], 9, GOLD_D)
    # body, chest, hind feet planted wide and proud
    c.ellipse(bx, by+96, 158, 168, GOLD_D)
    c.ellipse(bx, by+88, 148, 160, GOLD)
    c.ellipse(bx, by+104, 92, 124, CREAM)
    c.ellipse(bx-128, by+238, 74, 36, GOLD_L, -0.25)
    c.ellipse(bx+128, by+238, 74, 36, GOLD_L, 0.25)
    for px in (bx-152, bx-126, bx-100, bx+100, bx+126, bx+152):
        c.line(px, by+224, px, by+248, 6, GOLD_D)
    # front legs reaching to wherever the helping paws must be
    for paw, sx in ((paw_l, bx-118), (paw_r, bx+118)):
        c.line(sx, by+96, paw[0], paw[1], 62, GOLD_D)
        c.line(sx, by+96, paw[0], paw[1], 48, GOLD)
        c.ellipse(paw[0], paw[1], 40, 32, GOLD_L)
        for dx in (-18, 0, 18):
            c.line(paw[0]+dx, paw[1]-14, paw[0]+dx, paw[1]+12, 6, GOLD_D)
    # collar with a round badge: this is, technically, the guard dog
    c.curve([(bx-84, by-34), (bx, by+8), (bx+84, by-34)], 30, RED)
    c.ellipse(bx, by+16, 22, 22, BADGE)
    sparkle(c, bx, by+16, 13, WHITE)
    dog_face(c, bx, by-118, look=look)

def raccoon(c, x, y, s=1.0, paw_l=None, paw_r=None, tail_side=-1):
    # striped tail curling out behind, the thief's signature
    c.curve([(x+tail_side*42*s, y+78*s), (x+tail_side*132*s, y+102*s),
             (x+tail_side*158*s, y-24*s)], int(64*s), GREY_D)
    c.curve([(x+tail_side*42*s, y+78*s), (x+tail_side*132*s, y+102*s),
             (x+tail_side*158*s, y-24*s)], int(50*s), GREY)
    for px, py in ((104, 96), (140, 66), (154, 22), (158, -18)):
        c.line(x+tail_side*(px-24)*s, y+py*s, x+tail_side*(px+24)*s, y+(py-8)*s,
               int(16*s), GREY_D)
    c.ellipse(x+tail_side*158*s, y-30*s, int(24*s), int(28*s), GREY_L, tail_side*0.3)
    # body and pale belly
    c.ellipse(x, y+52*s, int(66*s), int(76*s), GREY_D)
    c.ellipse(x, y+48*s, int(58*s), int(70*s), GREY)
    c.ellipse(x, y+66*s, int(36*s), int(48*s), GREY_L)
    # little feet
    c.ellipse(x-40*s, y+122*s, int(28*s), int(15*s), GREY_D, -0.2)
    c.ellipse(x+40*s, y+122*s, int(28*s), int(15*s), GREY_D, 0.2)
    # arms reaching to their targets, defaulting to a happy wave
    paw_l = paw_l or (x-84*s, y-6*s)
    paw_r = paw_r or (x+84*s, y-34*s)
    for sx, paw in ((x-48*s, paw_l), (x+48*s, paw_r)):
        c.line(sx, y+30*s, paw[0], paw[1], int(30*s), GREY_D)
        c.line(sx, y+30*s, paw[0], paw[1], int(21*s), GREY)
        c.ellipse(paw[0], paw[1], int(17*s), int(15*s), GREY_D)
    # pointy ears, white face, dark burglar mask, pleased grin
    c.poly([(x-58*s, y-52*s), (x-70*s, y-108*s), (x-18*s, y-78*s)], GREY_D)
    c.poly([(x+58*s, y-52*s), (x+70*s, y-108*s), (x+18*s, y-78*s)], GREY_D)
    c.poly([(x-52*s, y-64*s), (x-58*s, y-94*s), (x-28*s, y-74*s)], PINK)
    c.poly([(x+52*s, y-64*s), (x+58*s, y-94*s), (x+28*s, y-74*s)], PINK)
    c.ellipse(x, y-38*s, int(64*s), int(56*s), GREY_D)
    c.ellipse(x, y-40*s, int(57*s), int(50*s), WHITE)
    c.ellipse(x, y-48*s, int(56*s), int(24*s), GREY_D, -0.06)
    for ex in (x-26*s, x+26*s):
        c.ellipse(ex, y-50*s, int(13*s), int(14*s), WHITE)
        c.ellipse(ex+4*s, y-48*s, int(7*s), int(8*s), INK)
        c.ellipse(ex+6*s, y-52*s, int(3*s), int(3*s), WHITE)
    c.ellipse(x, y-20*s, int(11*s), int(8*s), INK)
    c.curve([(x, y-12*s), (x-18*s, y+2*s), (x-34*s, y-6*s)], int(6*s), INK)
    c.curve([(x, y-12*s), (x+20*s, y+4*s), (x+38*s, y-8*s)], int(6*s), INK)
    c.ellipse(x-44*s, y-14*s, int(13*s), int(8*s), PINK)
    c.ellipse(x+44*s, y-14*s, int(13*s), int(8*s), PINK)
    for dy in (-18, -8):
        c.line(x-34*s, y+dy*s, x-72*s, y+(dy-6)*s, 4, GREY_D)
        c.line(x+34*s, y+dy*s, x+72*s, y+(dy-6)*s, 4, GREY_D)

def draw_a(c):
    # Variant A, the boost: both paws lift the raccoon to the cookie jar.
    kitchen(c, counter_x=520, counter_y=548)
    jar(c, 868, 548, 158, 196)
    donut(c, 596, 526, 38); cheese(c, 668, 506, 64)
    sack(c, 724, 478, 0.78)
    dog_front(c, 330, 620, (548, 492), (650, 492), look=1)
    # raccoon stretched happily from the dog's paws toward the jar
    raccoon(c, 618, 356, 1.05, paw_l=(540, 296), paw_r=(792, 392), tail_side=-1)
    cookie(c, 806, 386, 36)
    heart(c, 150, 392, 26); heart(c, 196, 330, 19)
    sparkle(c, 742, 250, 22); sparkle(c, 470, 210, 18)
    cookie(c, 120, 884, 30); cookie(c, 902, 884, 28)

def draw_b(c):
    # Variant B, the handoff: sausages passed up to the sack on the counter.
    kitchen(c, counter_x=0, counter_y=548)
    jar(c, 884, 548, 150, 186)
    cheese(c, 528, 504, 70); donut(c, 428, 528, 36)
    # dog below handing up a whole string of sausages, beaming with pride
    dog_front(c, 300, 648, (124, 652), (452, 436), look=1)
    sausages(c, 446, 414, 0.95)
    c.ellipse(452, 436, 38, 29, GOLD_L)
    for dx in (-16, 0, 16):
        c.line(452+dx, 423, 452+dx, 447, 6, GOLD_D)
    # raccoon on the counter stuffing its sack, one paw grabbing the sausages
    raccoon(c, 624, 418, 1.02, paw_l=(556, 452), paw_r=(714, 428), tail_side=1)
    sack(c, 756, 472, 0.95)
    cookie(c, 720, 422, 30)
    heart(c, 128, 386, 25); heart(c, 452, 300, 20)
    sparkle(c, 540, 238, 20); sparkle(c, 150, 300, 17)
    cookie(c, 856, 888, 29); cookie(c, 118, 890, 27)

def draw_c(c):
    # Variant C, the ladder: the raccoon climbs the dog like a step stool.
    kitchen(c, counter_x=636, counter_y=520)
    jar(c, 880, 520, 154, 190)
    cookie(c, 726, 494, 33); donut(c, 806, 500, 34)
    cheese(c, 950, 474, 62)
    # dog on all fours in profile, head turned to us, grinning proudly
    bx, by = 380, 700
    c.curve([(bx-238, by-40), (bx-330, by-110), (bx-318, by-216)], 50, GOLD_D)
    c.curve([(bx-238, by-40), (bx-330, by-110), (bx-318, by-216)], 35, GOLD)
    c.ellipse(bx-316, by-224, 28, 36, CREAM, 0.4)
    for r in (52, 84):
        c.curve([(bx-352, by-250), (bx-392, by-170), (bx-356, by-96)], 9, GOLD_D)
    for lx in (bx-168, bx+150):
        c.rrect(lx-34, by+52, lx+34, by+212, 28, GOLD_D)
        c.rrect(lx-26, by+52, lx+26, by+206, 24, GOLD)
        c.ellipse(lx+8, by+216, 46, 24, GOLD_L)
    c.ellipse(bx, by, 252, 114, GOLD_D)
    c.ellipse(bx, by-10, 242, 106, GOLD)
    c.ellipse(bx+40, by+52, 170, 66, CREAM)
    # front leg planted firm so the living ladder does not wobble
    c.rrect(bx+196, by+40, bx+258, by+212, 28, GOLD_D)
    c.rrect(bx+204, by+40, bx+250, by+206, 24, GOLD)
    c.ellipse(bx+236, by+216, 46, 24, GOLD_L)
    # collar and badge at the neck, head turned to the viewer
    c.curve([(bx+168, by-96), (bx+224, by-30), (bx+196, by+42)], 30, RED)
    c.ellipse(bx+222, by+34, 21, 21, BADGE)
    dog_face(c, bx+238, by-128, look=1)
    # raccoon mid-climb on the dog's back, sack in one paw, reaching onward
    raccoon(c, 424, 446, 0.98, paw_l=(330, 452), paw_r=(556, 400), tail_side=-1)
    sack(c, 292, 508, 0.78)
    cookie(c, 570, 394, 32)
    heart(c, 120, 356, 24); heart(c, 660, 300, 19)
    sparkle(c, 560, 252, 20); sparkle(c, 210, 268, 17)
    cookie(c, 132, 896, 28); cookie(c, 906, 888, 28)

def main():
    c = C(WALL)
    {"a": draw_a, "b": draw_b, "c": draw_c}[VARIANT](c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes(c.px))

if __name__ == "__main__":
    main()
