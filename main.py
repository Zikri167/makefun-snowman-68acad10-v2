#!/usr/bin/env python3
"""Snowman ice-cream seller scooping his own belly. Pure stdlib PNG art."""
import math
import os
import struct
import sys
import zlib

OUT = 1024
SS = 2
W = H = OUT * SS
INK = (23, 50, 74)
WHITE = (255, 255, 255)
SNOW_SHADE = (196, 230, 250)
ICE_BLUE = (168, 220, 248)
DEEP_BLUE = (74, 157, 211)
RED = (238, 64, 64)
DARK_RED = (196, 38, 52)
ORANGE = (247, 127, 34)
BROWN = (110, 66, 35)
PINK = (255, 158, 178)
GOLD = (255, 196, 36)
TEAL = (0, 178, 178)
PURPLE = (148, 92, 220)
MINT = (52, 196, 128)
BERRY = (238, 64, 120)

buf = bytearray(W * H * 3)


def sc(v):
    return v * SS


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x, y, w, h, color):
    for yy in range(int(sc(y)), int(sc(y + h))):
        span(yy, sc(x), sc(x + w) - 1, color)


def gradient(y0, y1, top, bottom):
    for yy in range(int(sc(y0)), int(sc(y1))):
        t = (yy / SS - y0) / max(1.0, y1 - y0)
        c = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        span(yy, 0, W - 1, c)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = sc(cx), sc(cy), sc(rx), sc(ry)
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy + 0.5 - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, cx - dx, cx + dx, color)


def poly(points, color):
    pts = [(sc(x), sc(y)) for x, y in points]
    ys = [p[1] for p in pts]
    n = len(pts)
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        yc = yy + 0.5
        hits = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                hits.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(yy, hits[i], hits[i + 1], color)


def stroke(points, width, color, closed=False):
    pts = list(points)
    if closed:
        pts.append(pts[0])
    r = width / 2
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln * r, dx / ln * r
        poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
              (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    for x, y in pts:
        ellipse(x, y, r, r, color)


def shape(points, fill, width=7, ink=INK):
    poly(points, fill)
    if width:
        stroke(points, width, ink, closed=True)


def disc(cx, cy, rx, ry, fill, width=7, ink=INK):
    if width:
        ellipse(cx, cy, rx + width / 2, ry + width / 2, ink)
    ellipse(cx, cy, rx, ry, fill)


def ellipse_pts(cx, cy, rx, ry, a0=0, a1=360, n=64, rot=0):
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        r = math.radians(rot)
        out.append((cx + x * math.cos(r) - y * math.sin(r),
                    cy + x * math.sin(r) + y * math.cos(r)))
    return out


def bez(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def crescent(cx, cy, rx, ry, a0, a1, depth, color):
    outer = ellipse_pts(cx, cy, rx, ry, a0, a1, 40)
    inner = ellipse_pts(cx, cy, rx - depth, ry - depth, a1, a0, 40)
    poly(outer + inner, color)


def drop(cx, cy, s, color=ICE_BLUE):
    pts = [(cx, cy - s)]
    pts += bez((cx, cy - s), (cx + s * 0.85, cy + s * 0.25),
               (cx + s * 0.62, cy + s), (cx, cy + s), 16)
    pts += bez((cx, cy + s), (cx - s * 0.62, cy + s),
               (cx - s * 0.85, cy + s * 0.25), (cx, cy - s), 16)
    shape(pts, color, 5)


def sprinkles(items, length=17, width=7):
    for x, y, ang, color in items:
        r = math.radians(ang)
        dx, dy = length / 2 * math.cos(r), length / 2 * math.sin(r)
        stroke([(x - dx, y - dy), (x + dx, y + dy)], width, color)


def starfish(cx, cy, r, color):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rad = r if i % 2 == 0 else r * 0.52
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    stroke(pts, 15, INK, closed=True)
    shape(pts, color, 0)
    stroke(pts, 9, color, closed=True)
    for dx, dy in [(0, 0), (0, -16), (-15, 8), (15, 8), (-8, -4), (9, -3)]:
        ellipse(cx + dx, cy + dy, 3.5, 3.5, (255, 226, 170))


def shell(cx, cy, r):
    pts = ellipse_pts(cx, cy, r, r * 0.86, 180, 360, 28)
    pts += [(cx + r * 0.72, cy + r * 0.62), (cx - r * 0.72, cy + r * 0.62)]
    shape(pts, (255, 176, 196), 6)
    for ang in (-55, -28, 0, 28, 55):
        a = math.radians(ang - 90)
        stroke([(cx, cy + r * 0.55),
                (cx + r * 0.88 * math.cos(a), cy + r * 0.76 * math.sin(a))],
               5, BERRY)
    ellipse(cx, cy + r * 0.55, 6, 5, GOLD)


def twig(points, width=13):
    stroke(points, width + 7, INK)
    stroke(points, width, BROWN)


def fingers(x, y, angles, length=42):
    for a in angles:
        r = math.radians(a)
        twig([(x, y), (x + length * math.cos(r), y + length * math.sin(r))], 8)


def background():
    gradient(0, 440, (43, 174, 238), (190, 238, 255))
    gradient(440, 645, (10, 166, 180), (24, 196, 196))
    gradient(645, 1024, (255, 224, 150), (250, 199, 112))
    # foam edge where sea meets sand
    foam = [(x, 645 + 10 * math.sin(x / 90)) for x in range(0, 1025, 32)]
    stroke(foam, 13, WHITE)
    for x, y, ln in [(60, 500, 70), (210, 565, 55), (40, 600, 80),
                     (600, 505, 60), (655, 590, 45)]:
        stroke([(x, y), (x + ln, y)], 7, (190, 245, 245))
    # one small cloud, kept out of the way
    for cx, cy, r in [(120, 105, 42), (168, 88, 54), (218, 108, 40)]:
        ellipse(cx, cy, r, r * 0.72, WHITE)
    rect(105, 95, 130, 38, WHITE)
    # a couple of sand speckles only
    for x, y in [(80, 760), (150, 965), (960, 800), (70, 880)]:
        ellipse(x, y, 9, 4, (232, 176, 92))
    # two tidy colour accents in the empty sand, clear of puddle and crab
    starfish(66, 824, 31, (255, 138, 88))
    shell(64, 716, 30)


def sun():
    cx, cy = 862, 148
    for k in range(12):
        a = math.radians(k * 30 + 8)
        a1, a2 = a - 0.13, a + 0.13
        shape([(cx + 92 * math.cos(a1), cy + 92 * math.sin(a1)),
               (cx + 150 * math.cos(a), cy + 150 * math.sin(a)),
               (cx + 92 * math.cos(a2), cy + 92 * math.sin(a2))],
              (255, 170, 30), 6)
    disc(cx, cy, 96, 96, (255, 205, 45), 8)
    ellipse(cx - 28, cy - 30, 46, 34, (255, 226, 110))
    # smug grin, eyes glancing down-left at the snowman
    for ex in (cx - 38, cx + 38):
        disc(ex, cy - 12, 17, 21, WHITE, 5)
        ellipse(ex - 6, cy - 2, 8, 11, INK)
        ellipse(ex - 9, cy - 7, 3, 4, WHITE)
    stroke(bez((cx - 48, cy - 52), (cx - 30, cy - 66),
               (cx - 12, cy - 62), (cx - 4, cy - 50)), 8, INK)
    stroke(bez((cx + 8, cy - 50), (cx + 24, cy - 64),
               (cx + 44, cy - 62), (cx + 52, cy - 48)), 8, INK)
    grin = bez((cx - 52, cy + 28), (cx - 18, cy + 72),
               (cx + 38, cy + 70), (cx + 58, cy + 18))
    grin += bez((cx + 58, cy + 18), (cx + 30, cy + 42),
                (cx - 22, cy + 44), (cx - 52, cy + 28))
    shape(grin, (150, 62, 30), 6)
    ellipse(cx - 66, cy + 26, 17, 10, (255, 160, 90))
    ellipse(cx + 68, cy + 24, 17, 10, (255, 160, 90))


def cart():
    # small cart at the right; its awning shades the cart, not the snowman
    for i in range(5):
        x = 742 + i * 52
        c = RED if i % 2 == 0 else WHITE
        shape([(x, 468), (x + 52, 468), (x + 48, 540), (x + 4, 540)], c, 6)
        # scalloped valance so the awning reads as a vendor canopy
        shape(ellipse_pts(x + 26, 540, 26, 18, 0, 180, 24), c, 6)
    disc(742, 464, 10, 10, GOLD, 5)
    disc(1000, 464, 10, 10, GOLD, 5)
    stroke([(762, 548), (762, 640)], 10, BROWN)
    stroke([(978, 548), (978, 640)], 10, BROWN)
    # big flavour scoops under the awning, dripping over their tubs
    flavours = [(810, (255, 130, 165)), (878, (118, 226, 172)),
                (946, (255, 232, 168))]
    for cx, c in flavours:
        disc(cx, 588, 34, 31, c, 6)
        disc(cx + 20, 611, 7, 13, c, 4)
        ellipse(cx - 12, 575, 11, 6, WHITE)
    sprinkles([(798, 588, -30, TEAL), (822, 600, 35, GOLD),
               (866, 596, 25, BERRY), (890, 582, -40, PURPLE),
               (934, 584, 40, TEAL), (956, 600, -25, BERRY)], 13, 6)
    shape([(748, 622), (990, 622), (978, 748), (760, 748)], WHITE, 8)
    shape([(754, 682), (984, 682), (978, 748), (760, 748)], RED, 0)
    stroke([(754, 682), (984, 682)], 7, INK)
    # painted cone emblem on the cart front: vendor signal, no words needed
    shape([(838, 682), (900, 682), (869, 742)], (238, 168, 84), 7)
    stroke([(852, 688), (864, 722)], 5, (196, 120, 52))
    stroke([(886, 688), (874, 722)], 5, (196, 120, 52))
    disc(869, 660, 37, 29, (255, 130, 165), 7)
    disc(892, 682, 8, 13, (255, 130, 165), 4)
    ellipse(852, 648, 12, 6, WHITE)
    sprinkles([(856, 662, -35, TEAL), (878, 652, 30, GOLD),
               (884, 670, -20, PURPLE)], 13, 6)
    # wheel tucked under the cart's right corner, clear of the crab's eyes
    disc(958, 766, 37, 37, DARK_RED, 8)
    for a in range(0, 360, 60):
        r = math.radians(a)
        stroke([(958, 766), (958 + 31 * math.cos(r), 766 + 31 * math.sin(r))], 6, INK)
    disc(958, 766, 12, 12, GOLD, 6)
    stroke([(782, 748), (774, 796), (812, 796)], 11, BROWN)


def puddle():
    disc(385, 938, 335, 54, ICE_BLUE, 8)
    disc(300, 928, 210, 34, (205, 240, 255), 0)
    for x, y in [(150, 930), (620, 922)]:
        ellipse(x, y, 26, 9, WHITE)


def snowman_body():
    # huge belly, slightly lopsided from melting
    disc(385, 695, 262, 248, WHITE, 9)
    crescent(385, 695, 252, 238, -20, 70, 30, SNOW_SHADE)
    # melt drips running down the belly sides
    for x, y0, ln in [(172, 720, 105), (596, 690, 130)]:
        stroke([(x, y0), (x - 6, y0 + ln)], 14, ICE_BLUE)
        drop(x - 6, y0 + ln + 16, 17)
    # big coral vendor apron: chest panel + flared skirt. The crater is
    # drawn on top of it, so coral borders the crater on every side and
    # the vendor read lands before the joke does.
    coral = (255, 107, 91)
    stroke([(334, 506), (340, 470)], 13, INK)
    stroke([(334, 506), (340, 470)], 8, coral)
    stroke([(462, 506), (436, 470)], 13, INK)
    stroke([(462, 506), (436, 470)], 8, coral)
    # waist ties knotted at both sides, ribbon tails resting on the snow
    shape([(282, 602), (214, 634), (238, 664), (286, 638)], coral, 6)
    shape([(514, 602), (578, 630), (558, 660), (510, 638)], coral, 6)
    panel = [(318, 500), (478, 500)]
    panel += bez((478, 500), (522, 598), (568, 652), (563, 742))
    panel += bez((563, 742), (557, 822), (522, 874), (462, 884))
    panel += [(334, 884)]
    panel += bez((334, 884), (274, 874), (239, 822), (233, 742))
    panel += bez((233, 742), (228, 652), (274, 598), (318, 500))
    shape(panel, coral, 8)
    # white piping inset from the edge: fabric trim framing the crater
    piping = bez((300, 606), (262, 660), (254, 700), (256, 742))
    piping += bez((256, 742), (261, 806), (292, 848), (342, 860))
    piping += [(454, 860)]
    piping += bez((454, 860), (504, 848), (535, 806), (540, 742))
    piping += bez((540, 742), (542, 700), (534, 660), (496, 606))
    stroke(piping, 7, WHITE)
    # apron pocket with teal trim on the chest, above the crater
    shape([(366, 526), (430, 526), (424, 572), (372, 572)], WHITE, 6)
    stroke([(368, 540), (428, 540)], 7, TEAL)

def crater():
    cx, cy = 398, 718
    disc(cx, cy, 122, 104, ICE_BLUE, 10)
    # inner bowl pushed down-right: the hollow is deepest on one side,
    # so it reads as a dug-out scoop crater, not a flat target
    disc(cx + 14, cy + 14, 94, 78, (186, 228, 250), 0)
    disc(cx + 32, cy + 32, 66, 52, (140, 205, 242), 0)
    crescent(cx + 6, cy + 8, 104, 88, 15, 165, 26, (110, 188, 235))
    # asymmetric scoop scallops: overlapping arcs of different sizes,
    # each with a pale lip highlight, like repeated digs of the scoop
    grooves = [((356, 688), 60, 40, 15, 195), ((448, 724), 54, 38, -25, 155),
               ((378, 768), 64, 34, 5, 175), ((462, 668), 38, 26, 35, 205),
               ((330, 742), 40, 30, 60, 230)]
    for (gx, gy), rx, ry, a0, a1 in grooves:
        stroke(ellipse_pts(gx, gy, rx, ry, a0, a1, 36), 9, DEEP_BLUE)
        stroke(ellipse_pts(gx, gy - 7, rx, ry, a0 + 18, a1 - 18, 32),
               4, (235, 250, 255))
    # chipped rim highlights along the top edge
    for a in (220, 285, 335):
        r = math.radians(a)
        ellipse(cx + 108 * math.cos(r), cy + 92 * math.sin(r), 16, 10, WHITE)
    # melt drips escaping below, over the apron hem
    for x, ln in [(330, 56), (452, 70)]:
        stroke([(x, cy + 92), (x, cy + 92 + ln)], 15, ICE_BLUE)
        drop(x, cy + 104 + ln, 16)

def scooping_arm():
    # left twig arm drives a metal scoop into the belly crater
    arm = bez((205, 565), (112, 596), (122, 686), (212, 700))
    twig(arm, 15)
    # handle from twig fingers to the scoop bowl at the crater rim
    stroke([(212, 700), (312, 706)], 27, INK)
    stroke([(212, 700), (312, 706)], 17, (150, 165, 180))
    fingers(222, 690, [65, 95, 125], 34)
    # scoop bowl biting into the crater's left edge, full of snow
    bowl = ellipse_pts(362, 694, 64, 50, 0, 180, 36)
    shape(bowl, (160, 184, 205), 9)
    disc(362, 668, 57, 44, WHITE, 8)
    ellipse(342, 654, 22, 14, SNOW_SHADE)
    ellipse(386, 660, 14, 10, SNOW_SHADE)
    # a few sprinkles already on the fresh ball: same product as the cone
    sprinkles([(338, 652, -30, BERRY), (368, 644, 25, TEAL),
               (388, 668, -45, GOLD), (348, 682, 40, PURPLE)], 13, 6)
    # bright arc on the metal bowl so the scoop reads as a scoop
    stroke(ellipse_pts(362, 694, 50, 38, 25, 155, 28), 6, (225, 240, 250))
    # snow crumbs flying off the dig
    for x, y, r in [(280, 616, 10), (322, 596, 8)]:
        disc(x, y, r, r, WHITE, 4)


def cone_and_crab():
    # right twig arm offers the finished cone toward the crab;
    # arm first so the cone occludes it and the hand grips from behind
    twig(bez((540, 602), (580, 626), (612, 654), (642, 684)), 15)
    shape([(596, 596), (716, 596), (656, 768)], (238, 168, 84), 8)
    for i in range(-1, 2):
        stroke([(656 + i * 30 - 30, 620), (656 + i * 12, 720)], 6, (196, 120, 52))
        stroke([(656 + i * 30 + 30, 620), (656 + i * 12, 720)], 6, (196, 120, 52))
    shape([(590, 578), (722, 578), (716, 612), (596, 612)], (214, 138, 62), 7)
    # snow scoop on top with a coal button for a cherry
    disc(656, 526, 68, 62, WHITE, 8)
    crescent(656, 526, 62, 56, -30, 80, 20, SNOW_SHADE)
    # rainbow sprinkles on the snow scoop: finished product, still snow-white
    sprinkles([(618, 500, -30, BERRY), (648, 490, 25, TEAL),
               (684, 500, -45, GOLD), (704, 530, 35, PURPLE),
               (628, 530, 50, GOLD), (662, 522, -20, RED),
               (690, 554, 15, TEAL), (632, 558, -40, PURPLE),
               (660, 556, 45, BERRY), (606, 534, 65, MINT),
               (692, 486, 55, MINT), (640, 548, 10, TEAL)])
    drop(612, 582, 15)
    disc(656, 460, 20, 20, INK, 0)
    ellipse(649, 453, 6, 6, WHITE)
    # three small fingertips grip the cone's left edge; the hand itself
    # stays behind the cone, so nothing crosses its face
    for x0, y0, x1, y1 in [(604, 646, 626, 654), (614, 678, 636, 686),
                           (626, 708, 646, 714)]:
        twig([(x0, y0), (x1, y1)], 8)

    # crab customer in the lower foreground, clear of the cart: the whole
    # cart front, emblem and wheel stay visible above his claws
    cx, cy = 782, 922
    for sx in (-1, 1):
        stroke(bez((cx + sx * 66, cy + 30), (cx + sx * 118, cy + 44),
                   (cx + sx * 132, cy + 68), (cx + sx * 144, cy + 82)), 15, INK)
        stroke(bez((cx + sx * 66, cy + 30), (cx + sx * 118, cy + 44),
                   (cx + sx * 132, cy + 68), (cx + sx * 144, cy + 82)),
               9, (240, 96, 52))
    # arms up but short: left claw reaches for the cone tip, right holds coin
    stroke(bez((cx - 72, cy - 14), (cx - 112, cy - 52),
               (cx - 108, cy - 92), (cx - 92, cy - 116)), 20, INK)
    stroke(bez((cx - 72, cy - 14), (cx - 112, cy - 52),
               (cx - 108, cy - 92), (cx - 92, cy - 116)), 13, (240, 96, 52))
    stroke(bez((cx + 72, cy - 14), (cx + 110, cy - 48),
               (cx + 104, cy - 78), (cx + 92, cy - 96)), 20, INK)
    stroke(bez((cx + 72, cy - 14), (cx + 110, cy - 48),
               (cx + 104, cy - 78), (cx + 92, cy - 96)), 13, (240, 96, 52))
    disc(cx - 92, cy - 128, 30, 26, (247, 110, 58), 7)
    disc(cx - 118, cy - 146, 18, 15, (247, 110, 58), 6)
    disc(cx + 92, cy - 104, 28, 24, (247, 110, 58), 7)
    disc(cx + 92, cy - 140, 29, 29, GOLD, 7)
    ellipse(cx + 92, cy - 140, 17, 17, (255, 220, 110))
    disc(cx, cy, 94, 56, (247, 110, 58), 8)
    ellipse(cx, cy + 20, 58, 28, (255, 166, 110))
    for ex in (cx - 32, cx + 32):
        stroke([(ex, cy - 44), (ex, cy - 74)], 11, INK)
        disc(ex, cy - 90, 20, 22, WHITE, 6)
        ellipse(ex - 5, cy - 96, 8, 11, INK)
        ellipse(ex - 8, cy - 101, 3, 4, WHITE)
    stroke(bez((cx - 32, cy - 6), (cx - 10, cy + 18),
               (cx + 18, cy + 18), (cx + 36, cy - 10)), 8, INK)
    ellipse(cx - 58, cy + 2, 15, 9, PINK)
    ellipse(cx + 58, cy + 2, 15, 9, PINK)

def head():
    cx, cy = 378, 318
    # sagging, lopsided head: wider than tall, droop on the right side
    pts = []
    for i in range(73):
        a = math.radians(i * 5)
        rx, ry = 172, 152
        x = cx + rx * math.cos(a)
        y = cy + ry * math.sin(a)
        if math.cos(a) > 0.35 and math.sin(a) > -0.2:
            y += 26 * math.cos(a)  # right cheek slumps down
        if math.sin(a) < -0.75:
            y += 10  # flattened, melting crown
        pts.append((x, y))
    shape(pts, WHITE, 9)
    crescent(cx, cy + 8, 160, 140, -15, 68, 24, SNOW_SHADE)
    # melt drips sliding off the slumped cheek and the left side
    stroke([(526, 368), (535, 446)], 21, (120, 205, 245))
    stroke([(531, 374), (538, 440)], 8, (205, 240, 255))
    drop(537, 468, 19)
    stroke([(216, 340), (212, 402)], 14, (120, 205, 245))
    drop(212, 420, 15)

    # paper vendor hat, tilted, sliding off
    hat = [(268, 196), (292, 104), (428, 128), (446, 224)]
    shape(hat, WHITE, 8)
    shape([(276, 168), (440, 196), (446, 224), (268, 196)], RED, 0)
    stroke([(276, 168), (440, 196)], 6, INK)
    disc(362, 140, 17, 15, PINK, 5)
    shape([(348, 152), (376, 152), (362, 178)], (238, 168, 84), 5)

    # raised nervous brows
    stroke(bez((262, 262), (288, 238), (322, 236), (340, 254)), 10, INK)
    stroke(bez((404, 252), (428, 230), (460, 232), (474, 250)), 10, INK)
    # eyes glancing down at the belly crater
    for ex, ey in [(302, 300), (438, 296)]:
        disc(ex, ey, 27, 32, WHITE, 6)
        ellipse(ex + 7, ey + 13, 13, 16, INK)
        ellipse(ex + 2, ey + 6, 5, 6, WHITE)
    # drooping carrot nose: long, pointed, wilting down-right, clear of the mouth
    carrot = [(372, 318), (470, 352), (548, 430), (556, 444),
              (528, 446), (442, 402), (366, 362)]
    shape(carrot, ORANGE, 7)
    for t in (0.3, 0.55, 0.78):
        x = 380 + 150 * t
        y = 336 + 92 * t
        stroke([(x - 12, y - 16), (x + 6, y + 14)], 6, (205, 94, 20))
    ellipse(374, 340, 17, 24, (255, 160, 80))
    # brave crooked grin, no teeth
    mouth = bez((262, 390), (294, 448), (366, 456), (408, 408))
    mouth += bez((408, 408), (362, 428), (302, 420), (262, 390))
    shape(mouth, (146, 44, 52), 7)
    tongue = bez((304, 432), (334, 452), (374, 446), (392, 424))
    tongue += bez((392, 424), (362, 436), (328, 436), (304, 432))
    poly(tongue, PINK)
    ellipse(258, 384, 30, 16, PINK)
    ellipse(512, 340, 24, 13, PINK)
    # sweat flying off
    drop(196, 214, 20)
    drop(566, 262, 18)
    drop(540, 168, 15)
    pass


def bowtie():
    shape([(378, 480), (318, 454), (318, 508)], RED, 7)
    shape([(378, 480), (438, 454), (438, 508)], RED, 7)
    disc(378, 481, 17, 17, DARK_RED, 6)


def draw():
    background()
    sun()
    cart()
    puddle()
    snowman_body()
    crater()
    scooping_arm()
    cone_and_crab()
    head()
    bowtie()


def downsample():
    out = bytearray(OUT * OUT * 3)
    stride = W * 3
    for y in range(OUT):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * OUT * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) >> 2
    return bytes(out)


def write_png(path, pixels):
    raw = bytearray()
    row = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += pixels[y * row:(y + 1) * row]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
           chunk(b"IEND", b""))
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        folder = (os.environ.get("MAKEFUN_OUTPUT_DIR") or
                  os.environ.get("OUTPUT_DIR") or "/output")
        path = os.path.join(folder, "entry.png")
    draw()
    write_png(path, downsample())
    print(path)


if __name__ == "__main__":
    main()
