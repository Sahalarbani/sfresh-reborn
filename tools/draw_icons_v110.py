#!/usr/bin/env python3
"""SFresh Reborn v1.1.0: draw the missing core icons in Reborn style.

Style contract (matched to the 867 asset icons): soft 3D/clay squircle
whose alpha shape is taken from the pack's own iconmask, diagonal brand
gradient, top highlight + bottom shade, thick glyph resembling the real
logo (never a generic category glyph), soft glyph shadow, and the
original iconupon border overlay on top.

Rerunnable: python3 tools/draw_icons_v110.py
Writes WebP q92 256x256 into drawable-nodpi and updates icon-map.json,
appfilter (res/xml + assets), drawable.xml (both) and icons.txt.
Package names come from real data only: old pack catalog
(sfresh-pack/tools/apps.json) + installed-launcher list from the phone.
ComponentInfo entries are added only for activities in that data.
"""
import html
import json
import math
import os
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
S = 4                      # supersample factor
W = 256 * S
WHITE = (255, 255, 255, 255)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_PATH = next(p for p in FONT_CANDIDATES if os.path.exists(p))
FONT_XB = FONT_PATH.replace("Black", "ExtraBold")
if not os.path.exists(FONT_XB):
    FONT_XB = FONT_PATH


def C(hexstr, a=255):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def font(size, xb=False):
    return ImageFont.truetype(FONT_XB if xb else FONT_PATH, int(size * S))


def _mask_alpha():
    im = Image.open(os.path.join(DRAW, "iconmask.webp")).convert("RGBA")
    return im.getchannel("A").resize((W, W), Image.LANCZOS)


def _border():
    im = Image.open(os.path.join(DRAW, "iconupon.webp")).convert("RGBA")
    return im.resize((W, W), Image.LANCZOS)


MASK = _mask_alpha()
BORDER = _border()


def tile(c1, c2=None):
    """Brand gradient squircle with clay shading."""
    c2 = c2 or c1
    grad = Image.linear_gradient("L").resize((W, W)).rotate(45, expand=False)
    base = Image.composite(Image.new("RGBA", (W, W), C(c2)),
                           Image.new("RGBA", (W, W), C(c1)), grad)
    # top-left soft highlight
    hl = Image.new("L", (W, W), 0)
    hd = ImageDraw.Draw(hl)
    hd.ellipse([-W * 0.35, -W * 0.55, W * 0.95, W * 0.45], fill=90)
    hl = hl.filter(ImageFilter.GaussianBlur(60 * S // 4))
    base = Image.composite(Image.new("RGBA", (W, W), (255, 255, 255, 255)),
                           base, hl.point(lambda v: int(v * 0.55)))
    # bottom shade
    sh = Image.new("L", (W, W), 0)
    sd = ImageDraw.Draw(sh)
    sd.ellipse([-W * 0.3, W * 0.62, W * 1.3, W * 1.55], fill=80)
    sh = sh.filter(ImageFilter.GaussianBlur(60 * S // 4))
    base = Image.composite(Image.new("RGBA", (W, W), (0, 0, 0, 255)),
                           base, sh.point(lambda v: int(v * 0.45)))
    base.putalpha(MASK)
    return base


def finish(base, glyph):
    """Glyph soft shadow + glyph + original border overlay, downscale."""
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sil = glyph.getchannel("A").point(lambda v: int(v * 0.38))
    shadow.putalpha(sil)
    shadow = Image.merge("RGBA", [Image.new("L", (W, W), 20)] * 3 +
                         [shadow.getchannel("A")])
    shadow = shadow.filter(ImageFilter.GaussianBlur(5 * S))
    out = base.copy()
    out.alpha_composite(shadow, (0, 6 * S))
    out.alpha_composite(glyph)
    out.alpha_composite(BORDER)
    out.putalpha(MASK)
    return out.resize((256, 256), Image.LANCZOS)


# ---- glyph drawing helpers (coordinates in 256-space) -------------------

def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([v * S for v in box], radius=r * S, fill=fill,
                        outline=outline, width=int(width * S))


def circ(d, cx, cy, r, fill=None, outline=None, width=1):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
              fill=fill, outline=outline, width=int(width * S))


def line(d, pts, fill, width, joint="curve"):
    d.line([(x * S, y * S) for x, y in pts], fill=fill,
           width=int(width * S), joint=joint)
    for x, y in (pts[0], pts[-1]):
        circ(d, x, y, width / 2, fill=fill)


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def arc(d, box, start, end, fill, width):
    d.arc([v * S for v in box], start, end, fill=fill, width=int(width * S))


def pieslice(d, box, start, end, fill):
    d.pieslice([v * S for v in box], start, end, fill=fill)


def text(d, cx, cy, s, size, fill, xb=False, max_w=210):
    f = font(size, xb)
    while d.textlength(s, font=f) > max_w * S and size > 10:
        size -= 2
        f = font(size, xb)
    d.text((cx * S, cy * S), s, font=f, fill=fill, anchor="mm")
    return size


def glyph_layer():
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


# ---- individual glyphs ---------------------------------------------------

def g_chrome(d):
    # white tile is the base; draw the coloured orb
    circ(d, 128, 128, 84, fill=C("#EA4335"))
    pieslice(d, [44, 44, 212, 212], 35, 155, fill=C("#FBBC05"))
    pieslice(d, [44, 44, 212, 212], 155, 275, fill=C("#34A853"))
    pieslice(d, [44, 44, 212, 212], 275, 35, fill=C("#EA4335"))
    # separators
    line(d, [(128, 128), (196, 88)], WHITE, 13)
    line(d, [(128, 128), (60, 88)], WHITE, 13)
    line(d, [(128, 128), (128, 210)], WHITE, 13)
    circ(d, 128, 128, 42, fill=WHITE)
    circ(d, 128, 128, 34, fill=C("#4285F4"))


def g_shopee(d):
    # shopping bag + S
    rr(d, [62, 78, 194, 208], 16, fill=WHITE)
    arc(d, [92, 40, 164, 112], 180, 360, WHITE, 15)
    text(d, 128, 146, "S", 92, C("#EE4D2D"))


def g_tokopedia(d):
    # owl face
    circ(d, 128, 134, 76, fill=WHITE)
    poly(d, [(66, 84), (92, 52), (104, 88)], WHITE)
    poly(d, [(190, 84), (164, 52), (152, 88)], WHITE)
    circ(d, 100, 122, 27, fill=C("#03AC0E"))
    circ(d, 156, 122, 27, fill=C("#03AC0E"))
    circ(d, 100, 122, 12, fill=WHITE)
    circ(d, 156, 122, 12, fill=WHITE)
    poly(d, [(128, 140), (112, 158), (144, 158)], C("#F9A825"))
    arc(d, [92, 150, 164, 206], 25, 155, C("#03AC0E"), 11)


def g_spotify(d):
    circ(d, 128, 128, 82, fill=C("#121212"))
    for i, (y, r) in enumerate([(96, 62), (128, 52), (158, 42)]):
        arc(d, [128 - r, y - r + 26, 128 + r, y + r + 26], 205, 335,
            C("#1ED760"), 15 - i * 2)


def g_gojek(d):
    text(d, 126, 122, "gojek", 62, C("#00AA13"), max_w=196)
    circ(d, 196, 148, 11, fill=C("#00AA13"))


def g_gopay(d):
    text(d, 128, 120, "gopay", 58, WHITE, max_w=196)
    arc(d, [66, 138, 190, 196], 15, 165, C("#7ED957"), 13)


def g_grab(d):
    text(d, 128, 128, "Grab", 76, WHITE, max_w=190)


def g_dana(d):
    # bold D letterform + wordmark
    line(d, [(88, 58), (88, 150)], WHITE, 20)
    arc(d, [88, 58, 178, 150], 270, 90, WHITE, 20)
    circ(d, 126, 104, 14, fill=WHITE)
    text(d, 128, 196, "DANA", 44, WHITE, max_w=170)


def g_ovo(d):
    text(d, 128, 128, "OVO", 84, WHITE, max_w=196)


def g_bca(d):
    text(d, 128, 118, "BCA", 86, WHITE, max_w=190)
    rr(d, [58, 162, 198, 176], 7, fill=C("#F5A800"))


def g_mybca(d):
    text(d, 128, 128, "myBCA", 64, C("#00529C"), max_w=200)


def g_brimo(d):
    text(d, 128, 122, "BRImo", 66, WHITE, max_w=200)
    arc(d, [62, 140, 194, 200], 20, 160, C("#F37021"), 13)


def g_livin(d):
    text(d, 128, 118, "livin'", 70, C("#003D79"), max_w=190)
    text(d, 128, 172, "by mandiri", 30, C("#003D79"), xb=True, max_w=170)


def g_roblox(d):
    # tilted square with hole, drawn rotated via polygon math
    cx, cy, r, ang = 128, 128, 78, math.radians(-14)
    def rot(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang),
                cy + x * math.sin(ang) + y * math.cos(ang))
    poly(d, [rot(-r, -r), rot(r, -r), rot(r, r), rot(-r, r)], C("#E8E8E8"))
    h = 30
    poly(d, [rot(-h, -h), rot(h, -h), rot(h, h), rot(-h, h)], C("#2B2B2B"))


def g_discord(d):
    # controller-ish face
    rr(d, [46, 66, 210, 196], 52, fill=WHITE)
    poly(d, [(62, 92), (88, 52), (112, 78)], WHITE)
    poly(d, [(194, 92), (168, 52), (144, 78)], WHITE)
    circ(d, 94, 132, 17, fill=C("#5865F2"))
    circ(d, 162, 132, 17, fill=C("#5865F2"))
    arc(d, [92, 138, 164, 192], 25, 155, C("#5865F2"), 12)


def g_netflix(d):
    poly(d, [(88, 44), (116, 44), (116, 212), (88, 212)], C("#B00610"))
    poly(d, [(140, 44), (168, 44), (168, 212), (140, 212)], C("#B00610"))
    poly(d, [(88, 44), (116, 44), (168, 212), (140, 212)], C("#E50914"))


def g_play(d):
    poly(d, [(84, 48), (84, 208), (128, 128)], C("#00D2FF"))
    poly(d, [(84, 48), (176, 104), (128, 128)], C("#00F076"))
    poly(d, [(84, 208), (176, 152), (128, 128)], C("#FF3A44"))
    poly(d, [(176, 104), (196, 128), (176, 152), (128, 128)], C("#FFCE00"))


def g_lazada(d):
    # heart-ish L ribbon
    poly(d, [(128, 196), (62, 118), (84, 62), (128, 92), (172, 62),
             (194, 118)], WHITE)
    poly(d, [(128, 196), (96, 128), (128, 104), (160, 128)], C("#F57224"))


def g_blibli(d):
    text(d, 128, 122, "blibli", 58, WHITE, max_w=198)
    for x in (74, 128, 182):
        circ(d, x, 168, 10, fill=C("#F7941E"))


def g_bukalapak(d):
    text(d, 128, 126, "B", 132, WHITE)


def g_traveloka(d):
    # paper-plane bird
    poly(d, [(48, 150), (208, 62), (140, 196), (118, 150)], WHITE)
    poly(d, [(118, 150), (208, 62), (104, 128)], C("#9AD1F5"))
    text(d, 128, 216, "traveloka", 30, WHITE, xb=True, max_w=190)


def g_tiket(d):
    rr(d, [48, 78, 208, 178], 18, fill=C("#0064D2"))
    circ(d, 48, 128, 16, fill=C("#FFC72C"))
    circ(d, 208, 128, 16, fill=C("#FFC72C"))
    text(d, 128, 128, "tiket", 54, WHITE, max_w=150)


def g_pln(d):
    poly(d, [(140, 36), (84, 140), (122, 140), (104, 220), (176, 108),
             (136, 108)], C("#FFD200"))
    text(d, 128, 222, "PLN", 34, WHITE, max_w=120)


def g_pertamina(d):
    # drop with P
    poly(d, [(128, 40), (176, 128), (80, 128)], C("#ED1C24"))
    circ(d, 128, 140, 52, fill=C("#00A651"))
    arc(d, [76, 88, 180, 192], 300, 120, C("#00539B"), 20)
    text(d, 128, 146, "P", 72, WHITE)


def g_capcut(d):
    poly(d, [(56, 56), (200, 56), (200, 92), (140, 128), (200, 164),
             (200, 200), (56, 200), (56, 164), (116, 128), (56, 92)], WHITE)


def g_zoom(d):
    rr(d, [44, 82, 160, 174], 22, fill=WHITE)
    poly(d, [(160, 108), (212, 80), (212, 176), (160, 148)], WHITE)


def g_slack(d):
    # four pinwheel bars with round heads (Slack mark geometry)
    rr(d, [58, 66, 138, 104], 19, fill=C("#36C5F0"))
    circ(d, 96, 128, 19, fill=C("#36C5F0"))
    rr(d, [152, 58, 190, 138], 19, fill=C("#2EB67D"))
    circ(d, 128, 96, 19, fill=C("#2EB67D"))
    rr(d, [118, 152, 198, 190], 19, fill=C("#E01E5A"))
    circ(d, 160, 128, 19, fill=C("#E01E5A"))
    rr(d, [66, 118, 104, 198], 19, fill=C("#ECB22E"))
    circ(d, 128, 160, 19, fill=C("#ECB22E"))


def g_notion(d):
    rr(d, [58, 48, 198, 208], 14, fill=C("#111111"))
    text(d, 128, 130, "N", 118, WHITE)


def g_termux(d):
    text(d, 104, 128, ">_", 92, C("#4ADE80"), max_w=180)


def g_minecraft(d):
    # grass block cube
    poly(d, [(128, 34), (216, 82), (128, 130), (40, 82)], C("#7CBD4F"))
    poly(d, [(40, 82), (128, 130), (128, 222), (40, 174)], C("#8A5A33"))
    poly(d, [(216, 82), (128, 130), (128, 222), (216, 174)], C("#6E4525"))
    for x, y in [(84, 120), (100, 158), (70, 150)]:
        rr(d, [x, y, x + 18, y + 18], 3, fill=C("#5DA23C"))
    for x, y in [(150, 140), (168, 118)]:
        rr(d, [x, y, x + 16, y + 16], 3, fill=C("#54341B"))


def g_ml(d):
    # gold M emblem
    poly(d, [(52, 196), (52, 76), (96, 128), (128, 84), (160, 128),
             (204, 76), (204, 196), (160, 196), (160, 132), (128, 168),
             (96, 132), (96, 196)], C("#F2B705"))
    poly(d, [(128, 40), (148, 66), (108, 66)], C("#F2B705"))


def g_freefire(d):
    # flame
    poly(d, [(128, 36), (160, 96), (196, 84), (184, 156), (206, 150),
             (178, 212), (78, 212), (50, 150), (72, 156), (60, 84),
             (96, 96)], C("#FF7A00"))
    poly(d, [(128, 116), (152, 164), (140, 212), (116, 212), (104, 164)],
         C("#FFD200"))


def g_pubg(d):
    # level-3 helmet: dome, brim, face guard with slits
    pieslice(d, [48, 30, 208, 190], 180, 360, fill=C("#3A3A3A"))
    rr(d, [40, 104, 216, 132], 13, fill=C("#1F1F1F"))
    poly(d, [(70, 132), (186, 132), (174, 214), (82, 214)], C("#4A4A4A"))
    rr(d, [86, 146, 170, 162], 8, fill=C("#141414"))
    for x in (104, 128, 152):
        rr(d, [x - 6, 176, x + 6, 202], 6, fill=C("#F2A900"))


def g_aliexpress(d):
    text(d, 128, 112, "Ali", 76, WHITE, max_w=170)
    arc(d, [58, 120, 198, 210], 25, 155, WHITE, 14)
    poly(d, [(188, 158), (206, 184), (172, 182)], WHITE)


def g_pinterest(d):
    circ(d, 128, 128, 80, fill=WHITE)
    text(d, 128, 136, "P", 118, C("#E60023"))


def g_reddit(d):
    circ(d, 128, 140, 68, fill=WHITE)
    circ(d, 62, 118, 20, fill=WHITE)
    circ(d, 194, 118, 20, fill=WHITE)
    line(d, [(128, 76), (168, 44)], WHITE, 13)
    circ(d, 182, 42, 17, fill=WHITE)
    circ(d, 102, 134, 13, fill=C("#FF4500"))
    circ(d, 154, 134, 13, fill=C("#FF4500"))
    arc(d, [94, 138, 162, 188], 25, 155, C("#FF4500"), 11)


def g_threads(d):
    circ(d, 128, 128, 34, outline=WHITE, width=17)
    arc(d, [52, 52, 204, 204], 300, 150, WHITE, 17)
    line(d, [(162, 128), (162, 168)], WHITE, 17)


def g_linkaja(d):
    arc(d, [56, 76, 150, 170], 90, 430, WHITE, 19)
    arc(d, [106, 86, 200, 180], 270, 250, C("#FFC72C"), 19)


def g_seabank(d):
    arc(d, [62, 52, 194, 150], 90, 430, C("#FF7A00"), 22)
    arc(d, [62, 106, 194, 204], 270, 250, C("#0057B8"), 22)


def g_jenius(d):
    text(d, 128, 128, "jenius", 56, WHITE, max_w=198)


def g_flip(d):
    arc(d, [58, 58, 198, 198], 300, 120, WHITE, 20)
    poly(d, [(196, 84), (214, 130), (166, 122)], WHITE)
    arc(d, [58, 58, 198, 198], 120, 300, C("#FFC72C"), 20)
    poly(d, [(60, 172), (42, 126), (90, 134)], C("#FFC72C"))


def _wa_bubble(d, badge=False):
    arc(d, [50, 44, 206, 200], 60, 420, WHITE, 19)
    poly(d, [(66, 176), (48, 218), (104, 198)], WHITE)
    # handset silhouette (own redrawn path, mapped 100-space -> tile)
    pts = [(37, 27), (31, 33), (32, 45), (40, 58), (52, 67), (64, 70),
           (71, 63), (71, 55), (66, 49), (58, 47), (51, 50), (48, 53),
           (41, 45), (37, 37), (39, 33), (38, 28)]
    poly(d, [(48 + x * 1.6, 48 + y * 1.6) for x, y in pts], WHITE)
    if badge:
        circ(d, 188, 188, 40, fill=C("#075E54"))
        circ(d, 188, 188, 40, outline=WHITE, width=7)
        text(d, 188, 190, "B", 52, WHITE)


def g_whatsapp(d):
    _wa_bubble(d, badge=False)


def g_whatsapp_business(d):
    _wa_bubble(d, badge=True)


# (label, package, tile c1, tile c2, glyph fn)
# Package source: old-pack catalog (apps.json) unless noted installed.
NEW_ICONS = [
    ("Chrome", "com.android.chrome", "#FFFFFF", "#E8EEF7", g_chrome),
    ("Shopee", "com.shopee.id", "#F65A35", "#D63A1B", g_shopee),
    ("Tokopedia", "com.tokopedia.tkpd", "#12B76A", "#028A0F", g_tokopedia),
    ("Spotify", "com.spotify.music", "#1ED760", "#128A43", g_spotify),
    ("Gojek", "com.gojek.app", "#FFFFFF", "#E6F7E9", g_gojek),
    ("GoPay", "com.gojek.gopay", "#00AED6", "#0077B6", g_gopay),
    ("Grab", "com.grabtaxi.passenger", "#00B14F", "#008A3D", g_grab),
    ("DANA", "id.dana", "#1E9BF0", "#0B6FC2", g_dana),
    ("OVO", "ovo.id", "#5B2CB4", "#3D1A7E", g_ovo),
    ("BCA mobile", "com.bca", "#00529C", "#003A6E", g_bca),
    ("myBCA", "com.bca.mybca.omni.android", "#FFFFFF", "#DCEBF8", g_mybca),
    ("BRImo", "id.co.bri.brimo", "#00529C", "#003A6E", g_brimo),
    ("Livin' by Mandiri", "id.bmri.livin", "#FFC72C", "#F5A800", g_livin),
    ("Roblox", "com.roblox.client", "#3A3A3A", "#141414", g_roblox),
    ("Discord", "com.discord", "#6B7CFF", "#4752C4", g_discord),
    ("Netflix", "com.netflix.mediaclient", "#1A1A1A", "#000000", g_netflix),
    ("Play Store", "com.android.vending", "#FFFFFF", "#E8EEF7", g_play),
    ("Lazada", "com.lazada.android", "#7B2FF7", "#F107A3", g_lazada),
    ("Blibli", "blibli.mobile.commerce", "#0095DA", "#0067B2", g_blibli),
    ("Bukalapak", "com.bukalapak.android", "#E31E52", "#B30F3C", g_bukalapak),
    ("Traveloka", "com.traveloka.android", "#1BA0E2", "#0B6FA8", g_traveloka),
    ("tiket.com", "com.tiket.gits", "#FFC72C", "#F5A800", g_tiket),
    ("PLN Mobile", "com.icon.pln123", "#00A2E8", "#0057A8", g_pln),
    ("MyPertamina", "com.dafturn.mypertamina", "#FFFFFF", "#F1F1F1",
     g_pertamina),
    ("CapCut", "com.lemon.lvoverseas", "#2B2B2B", "#000000", g_capcut),
    ("Zoom", "us.zoom.videomeetings", "#2D8CFF", "#0B5CFF", g_zoom),
    ("Slack", "com.Slack", "#FFFFFF", "#F1EAF6", g_slack),
    ("Notion", "notion.id", "#FFFFFF", "#ECECEC", g_notion),
    ("Termux", "com.termux", "#1C1C1C", "#000000", g_termux),
    ("Minecraft", "com.mojang.minecraftpe", "#5DA23C", "#3E7A26",
     g_minecraft),
    ("Mobile Legends", "com.mobile.legends", "#14264F", "#0A142E", g_ml),
    ("Free Fire", "com.dts.freefireth", "#2B2B2B", "#0D0D0D", g_freefire),
    ("PUBG Mobile", "com.tencent.ig", "#F2A900", "#C47F00", g_pubg),
    ("AliExpress", "com.alibaba.aliexpresshd", "#FF4747", "#D61F1F",
     g_aliexpress),
    ("Pinterest", "com.pinterest", "#E60023", "#B3001B", g_pinterest),
    ("Reddit", "com.reddit.frontpage", "#FF5700", "#E63E00", g_reddit),
    ("Threads", "com.instagram.barcelona", "#262626", "#000000", g_threads),
    ("LinkAja", "com.telkom.mwallet", "#ED1C24", "#B30F16", g_linkaja),
    ("SeaBank", "id.co.seabank.digitalbank", "#FFFFFF", "#EAF3FC",
     g_seabank),
    ("Jenius", "com.btpn.dc", "#7B2FF7", "#00B4A2", g_jenius),
    ("Flip", "id.flip", "#6548C9", "#452C9E", g_flip),
    ("WhatsApp Business", "com.whatsapp.w4b", "#25D366", "#128C7E",
     g_whatsapp_business),
]
# Redrawn in place (same drawable, mapping unchanged): stray "+" removed.
REDRAW = [("WhatsApp", "com.whatsapp", "#2BE07A", "#12A150", g_whatsapp)]
# Package-variant aliases -> existing drawable (no duplicate file).
ALIASES = {
    "com.ss.android.ugc.trill": "com_zhiliaoapp_musically",   # TikTok
    "com.canva.editor": "cn_canva_editor",                    # Canva global
    "com.amazon.mShop.android.shopping": "cn_amazon_mshop_android",
    "com.telkomsel.tcash": "com_telkom_mwallet",              # LinkAja lama
}
# Launcher activities from real data only (installed list on the phone).
COMPONENTS = {
    "com.android.chrome": "com.android.chrome/com.google.android.apps.chrome.Main",
    "com.roblox.client": "com.roblox.client/com.roblox.client.startup.LauncherAliasMain",
    "com.discord": "com.discord/com.discord.main.MainDefault",
    "com.android.vending": "com.android.vending/com.android.vending.AssetBrowserActivity",
    "com.icon.pln123": "com.icon.pln123/com.icon.pln123.MainActivity",
    "com.lemon.lvoverseas": "com.lemon.lvoverseas/com.vega.main.MainActivity",
    "com.mobile.legends": "com.mobile.legends/com.moba.unityplugin.MobaGameMainActivityWithExtractor",
    "com.pinterest": "com.pinterest/com.pinterest.activity.PinterestActivity",
    "com.gojek.gopay": "com.gojek.gopay/com.gojek.gopay.MainActivity",
    "com.whatsapp": "com.whatsapp/com.whatsapp.Main",
}


def resource_name(pkg):
    n = re.sub(r"[^a-z0-9]+", "_", pkg.lower()).strip("_")
    if not n or n[0].isdigit():
        n = "i_" + n
    return n


def render(c1, c2, fn):
    glyph, d = glyph_layer()
    fn(d)
    return finish(tile(c1, c2), glyph)


def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    labels = {}
    icons_txt = os.path.join(ROOT, "app/src/main/assets/icons.txt")
    for line in open(icons_txt, encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) == 3:
            labels[parts[2]] = parts[1]

    for label, pkg, c1, c2, fn in NEW_ICONS + REDRAW:
        name = icon_map.get(pkg) or resource_name(pkg)
        assert name not in icon_map.values() or icon_map.get(pkg) == name, \
            f"drawable collision {name}"
        render(c1, c2, fn).save(os.path.join(DRAW, name + ".webp"),
                                quality=92, method=4)
        icon_map[pkg] = name
        labels[pkg] = label
        print("drew", pkg, "->", name)
    labels.update({"com.zhiliaoapp.musically": "TikTok",
                   "cn.canva.editor": "Canva",
                   "cn.amazon.mShop.android": "Amazon"})
    for pkg, name in ALIASES.items():
        assert os.path.exists(os.path.join(DRAW, name + ".webp")), name
        icon_map[pkg] = name
        labels[pkg] = {"com.ss.android.ugc.trill": "TikTok", "com.canva.editor": "Canva", "com.amazon.mShop.android.shopping": "Amazon", "com.telkomsel.tcash": "LinkAja"}.get(pkg, pkg)
        print("alias", pkg, "->", name)

    # Bake icon_border glass into original mapped icons. New/redrawn icons
    # already carry the border from render(); tools/border-baked.json makes
    # this idempotent (never double-bake).
    baked_path = os.path.join(ROOT, "tools/border-baked.json")
    baked = set(json.load(open(baked_path))) if os.path.exists(baked_path) else set()
    fresh = {icon_map[p] for _, p, *_ in NEW_ICONS + REDRAW}
    border256 = Image.open(os.path.join(DRAW, "iconupon.webp")).convert("RGBA")
    count = 0
    for pkg, name in sorted(icon_map.items()):
        if "." not in pkg and pkg != "android":
            continue
        if name in fresh or name in baked:
            continue
        path = os.path.join(DRAW, name + ".webp")
        im = Image.open(path).convert("RGBA")
        im.alpha_composite(border256.resize(im.size, Image.LANCZOS))
        im.save(path, quality=92, method=4)
        baked.add(name)
        count += 1
    json.dump(sorted(baked), open(baked_path, "w"), indent=1)
    print(f"border baked into {count} original icons ({len(baked)} total recorded)")

    # appfilter: rebuild from icon-map, keep masking header shape
    items = []
    for pkg in sorted(icon_map):
        if "." not in pkg and pkg != "android":
            continue
        if pkg in COMPONENTS:
            items.append((f"ComponentInfo{{{COMPONENTS[pkg]}}}", icon_map[pkg]))
        items.append((pkg, icon_map[pkg]))
    # preserve pre-existing ComponentInfo entries from v1.0.0 appfilter
    old = open(os.path.join(ROOT, "app/src/main/res/xml/appfilter.xml"),
               encoding="utf-8").read()
    have = {c for c, _ in items}
    for m in re.finditer(r'component="(ComponentInfo\{[^"]+\})" drawable="([^"]+)"', old):
        if m.group(1) not in have and m.group(2) in icon_map.values():
            items.append((m.group(1), m.group(2)))
            have.add(m.group(1))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             f'<!-- SFresh Reborn appfilter v1.1.0: {len(icon_map)} ikon katalog,',
             f'     {mapped} paket terpetakan (sisanya aset tema di katalog).',
             '     Masking iOS glass varian F (keputusan user 2026-12-20): TANPA',
             '     iconback/background, iconmask bentuk squircle, iconupon border',
             '     glass, scale 1.05. Border glass juga di-bake ke semua ikon',
             '     terpetakan supaya seragam. ComponentInfo hanya data nyata. -->',
             '<resources>', '    <scale factor="1.05"/>',
             '    <iconmask img="iconmask"/>',
             '    <iconupon img="iconupon"/>']
    for comp, dr in items:
        lines.append(f'    <item component="{html.escape(comp, quote=True)}"'
                     f' drawable="{dr}"/>')
    lines.append('</resources>')
    appfilter = "\n".join(lines) + "\n"
    for path in ("app/src/main/res/xml/appfilter.xml",
                 "app/src/main/assets/appfilter.xml"):
        open(os.path.join(ROOT, path), "w", encoding="utf-8").write(appfilter)

    # catalog: unique drawables, new icons first-class entries
    seen, order = set(), []
    for pkg in sorted(icon_map, key=lambda p: (p in ALIASES, labels.get(p, p).lower(), p)):
        if icon_map[pkg] not in seen:
            seen.add(icon_map[pkg])
            order.append((icon_map[pkg], labels.get(pkg, pkg), pkg))
    dlines = ['<?xml version="1.0" encoding="utf-8"?>', '<resources>',
              '    <category title="Semua ikon"/>']
    for name, _, _ in order:
        dlines.append(f'    <item drawable="{name}"/>')
    dlines.append('</resources>')
    for path in ("app/src/main/res/xml/drawable.xml",
                 "app/src/main/assets/drawable.xml"):
        open(os.path.join(ROOT, path), "w", encoding="utf-8").write(
            "\n".join(dlines) + "\n")
    with open(icons_txt, "w", encoding="utf-8") as f:
        for name, label, pkg in order:
            f.write(f"{name}\t{label}\t{pkg}\n")
    json.dump(icon_map, open(os.path.join(ROOT, "tools/icon-map.json"), "w"),
              indent=1, sort_keys=True)
    print(f"catalog {len(order)} drawables, icon-map {len(icon_map)} entries,"
          f" {mapped} packages mapped, {len(items)} appfilter items")


if __name__ == "__main__":
    main()
