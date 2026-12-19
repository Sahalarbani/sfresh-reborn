#!/usr/bin/env python3
"""SFresh Reborn v1.2.0: cover the 43 installed-but-unmapped apps.

Style follows the user's preview reference (full tile, moderate rounded
corners from the pack iconmask, BIG saturated glyph resembling the real
logo, soft top highlight, thin glass border baked in, no iconback,
scale 1.05). 8 apps alias to an existing pack icon whose glyph is the
same app/variant (dialer/camera/calendar/gallery/messages/FM radio/
file manager/SIM toolkit); 35 are drawn new programmatically (PIL)
after looking at each app's real launcher icon on the phone — the
original icons are never copied as drawables. Chrome and Spotify from
v1.1.0 are redrawn in place (segmented orb / wifi-like arcs fixed).

Rerunnable: python3 tools/draw_icons_v120.py
Updates drawable-nodpi WebP, tools/icon-map.json, appfilter (res/xml +
assets), drawable.xml (both), icons.txt, tools/border-baked.json and
docs/contact-sheet-v1.2.0.jpg. Launcher activities below are real data
from the phone (DevMCP app list, 2026-12-20).
"""
import html
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from draw_icons_v110 import (C, S, WHITE, arc, circ, finish, glyph_layer,  # noqa: E402
                             line, pieslice, poly, rr, text, tile)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")


# ---- glyphs (256-space, big glyph, resembling the real logo) ------------

def g_alquran(d):
    # white geometric A/mountain on black (the app's own mark)
    poly(d, [(128, 42), (212, 214), (166, 214), (128, 122), (90, 214),
             (44, 214)], WHITE)
    poly(d, [(128, 122), (150, 168), (106, 168)], C("#0A0A0A"))
    rr(d, [84, 182, 172, 196], 6, fill=C("#0A0A0A"))


def g_alpha(d):
    # Magisk mask: pale face, rainbow forehead, dark moustache/beard
    d.ellipse([62 * S, 34 * S, 194 * S, 196 * S], fill=WHITE)
    poly(d, [(84, 168), (172, 168), (128, 228)], WHITE)
    for i, col in enumerate(["#E53935", "#FB8C00", "#FDD835", "#43A047",
                             "#1E88E5"]):
        arc(d, [78 + i * 7, 44 + i * 7, 178 - i * 7, 140 - i * 7],
            190, 350, C(col), 7)
    circ(d, 102, 116, 11, fill=C("#123B36"))
    circ(d, 154, 116, 11, fill=C("#123B36"))
    poly(d, [(128, 148), (84, 138), (70, 162), (104, 176), (128, 166),
             (152, 176), (186, 162), (172, 138)], C("#0E5A50"))


def g_apkmirror(d):
    text(d, 128, 132, "M", 168, WHITE, max_w=200)


def g_asisten(d):
    circ(d, 96, 96, 46, fill=C("#4285F4"))
    circ(d, 168, 104, 26, fill=C("#EA4335"))
    circ(d, 196, 76, 13, fill=C("#34A853"))
    circ(d, 152, 168, 30, fill=C("#FBBC05"))


def g_brave(d):
    # orange lion head / shield
    poly(d, [(128, 34), (196, 62), (188, 150), (128, 222), (68, 150),
             (60, 62)], C("#FB542B"))
    poly(d, [(128, 62), (172, 84), (166, 146), (128, 194), (90, 146),
             (84, 84)], C("#FF8A50"))
    poly(d, [(92, 96), (112, 82), (116, 108)], C("#FB542B"))
    poly(d, [(164, 96), (144, 82), (140, 108)], C("#FB542B"))
    circ(d, 108, 124, 9, fill=C("#7A1E05"))
    circ(d, 148, 124, 9, fill=C("#7A1E05"))
    poly(d, [(128, 142), (112, 158), (144, 158)], C("#7A1E05"))
    arc(d, [104, 152, 152, 192], 20, 160, C("#7A1E05"), 9)


def g_devbox(d):
    rr(d, [42, 52, 214, 204], 18, outline=C("#4ADE80"), width=11)
    for x, y in [(42, 52), (214, 52), (42, 204), (214, 204)]:
        circ(d, x, y, 12, fill=C("#4ADE80"))
    text(d, 124, 130, ">_", 96, C("#4ADE80"), max_w=170)
    circ(d, 74, 76, 7, fill=C("#F87171"))
    circ(d, 98, 76, 7, fill=C("#FBBF24"))


def g_devcheck(d):
    circ(d, 138, 62, 24, fill=WHITE)
    poly(d, [(112, 102), (152, 92), (132, 210), (92, 210)], WHITE)


def g_devmcp(d):
    text(d, 124, 130, ">_", 140, C("#B6F09C"), max_w=210)


def g_drxtool(d):
    rr(d, [40, 56, 216, 200], 20, fill=C("#1F2937"),
       outline=C("#9CA3AF"), width=8)
    line(d, [(40, 96), (216, 96)], C("#9CA3AF"), 7)
    circ(d, 66, 76, 8, fill=C("#F87171"))
    circ(d, 92, 76, 8, fill=C("#FBBF24"))
    circ(d, 118, 76, 8, fill=C("#34D399"))
    text(d, 120, 152, ">_", 78, C("#B6F09C"), max_w=150)


def _folder(d, body, tab, badge=None, badge_col="#6B7280"):
    poly(d, [(44, 78), (104, 78), (122, 100), (212, 100), (212, 196),
             (44, 196)], tab)
    rr(d, [44, 104, 212, 204], 14, fill=body)
    if badge:
        rr(d, [150, 148, 206, 204], 12, fill=WHITE)
        text(d, 178, 178, badge, 52, C(badge_col), max_w=50)


def g_filemanager_plus(d):
    _folder(d, C("#F59E0B"), C("#D97706"), badge="F")


def g_files_google(d):
    _folder(d, C("#4285F4"), C("#FBBC05"))
    poly(d, [(44, 78), (104, 78), (122, 100), (44, 100)], C("#34A853"))
    poly(d, [(44, 78), (76, 78), (44, 100)], C("#EA4335"))


def g_flow(d):
    # white widening flow/play shape with rainbow trailing edge
    poly(d, [(58, 82), (188, 58), (188, 198), (58, 174)], WHITE)
    for i, col in enumerate(["#4285F4", "#EA4335", "#FBBC05", "#34A853"]):
        rr(d, [188, 58 + i * 35, 202, 93 + i * 35], 4, fill=C(col))


def g_frlegends(d):
    # white racing helmet, dark visor
    pieslice(d, [48, 36, 208, 196], 180, 360, fill=WHITE)
    rr(d, [48, 112, 208, 196], 26, fill=WHITE)
    rr(d, [62, 104, 196, 142], 18, fill=C("#111827"))
    poly(d, [(112, 38), (144, 38), (144, 104), (112, 104)], C("#E53935"))
    rr(d, [96, 168, 168, 184], 8, fill=C("#9CA3AF"))


def g_gramophone(d):
    # black isometric record player with disc
    poly(d, [(128, 44), (208, 90), (208, 178), (128, 224), (48, 178),
             (48, 90)], C("#23272F"))
    poly(d, [(128, 44), (208, 90), (128, 136), (48, 90)], C("#343A45"))
    circ(d, 128, 92, 34, fill=C("#111318"))
    circ(d, 128, 92, 20, outline=C("#6B7280"), width=5)
    circ(d, 128, 92, 7, fill=WHITE)


def g_hma(d):
    # peeking face behind a door (hide-my-applist idea)
    rr(d, [128, 34, 222, 222], 10, fill=C("#8A8D6B"))
    circ(d, 104, 116, 52, fill=C("#FFE3D3"))
    pieslice(d, [52, 60, 156, 150], 180, 360, fill=C("#F9A8C9"))
    circ(d, 122, 122, 9, fill=C("#333333"))
    arc(d, [96, 132, 140, 168], 15, 140, C("#B3543F"), 8)
    circ(d, 196, 128, 9, fill=C("#5C5F45"))


def g_ksuw(d):
    rr(d, [52, 52, 204, 204], 16, outline=C("#111111"), width=16)
    line(d, [(84, 104), (172, 104)], C("#111111"), 16)
    line(d, [(84, 146), (140, 146)], C("#111111"), 16)
    circ(d, 172, 146, 11, fill=C("#111111"))


def g_lite(d):
    text(d, 128, 138, "f", 196, C("#1877F2"), max_w=130)


def g_muse(d):
    pts = []
    for i in range(61):
        t = i / 60
        x = 52 + t * 152
        y = 140 - 52 * abs(math.sin(t * math.pi * 2.2)) + 18 * t
        pts.append((x, y))
    line(d, pts, C("#2563EB"), 24)


def g_myim3(d):
    circ(d, 92, 84, 42, fill=C("#ED1C24"))
    text(d, 92, 86, "my", 44, WHITE, max_w=72)
    text(d, 134, 168, "im3", 96, C("#1A1A1A"), max_w=190)


def _android_head(d, cx, cy, r, col):
    pieslice(d, [cx - r, cy - r, cx + r, cy + r], 180, 360, fill=col)
    rr(d, [cx - r, cy - 4, cx + r, cy + 10], 5, fill=col)
    line(d, [(cx - r * 0.55, cy - r * 0.82), (cx - r * 0.85, cy - r * 1.18)],
         col, 11)
    line(d, [(cx + r * 0.55, cy - r * 0.82), (cx + r * 0.85, cy - r * 1.18)],
         col, 11)


def g_native(d):
    _android_head(d, 128, 118, 62, WHITE)
    circ(d, 104, 104, 9, fill=C("#FF8A65"))
    circ(d, 152, 104, 9, fill=C("#FF8A65"))
    poly(d, [(72, 132), (184, 132), (164, 214), (92, 214)], WHITE)
    circ(d, 128, 172, 17, outline=C("#FF8A65"), width=9)
    line(d, [(116, 184), (140, 160)], C("#FF8A65"), 9)


def g_patch(d):
    _android_head(d, 128, 142, 84, WHITE)
    circ(d, 96, 122, 11, fill=C("#0E7C86"))
    circ(d, 160, 122, 11, fill=C("#0E7C86"))


def g_pawxy(d):
    # black cat arm + paw on cyan
    poly(d, [(34, 222), (120, 96), (176, 128), (104, 222)], C("#14181D"))
    circ(d, 150, 104, 46, fill=C("#14181D"))
    for x, y in [(118, 66), (150, 52), (182, 66)]:
        circ(d, x, y, 17, fill=C("#14181D"))
        circ(d, x, y, 9, fill=WHITE)
    circ(d, 150, 112, 20, fill=WHITE)


def g_perekam(d):
    for r, col in [(74, "#F4A6A0"), (52, "#EE6B62")]:
        arc(d, [150 - r, 128 - r, 150 + r, 128 + r], 115, 245, C(col), 15)
    circ(d, 162, 128, 40, fill=C("#E53935"))


def g_sandi(d):
    circ(d, 92, 128, 44, outline=C("#4285F4"), width=24)
    rr(d, [128, 116, 196, 140], 10, fill=C("#FBBC05"))
    rr(d, [168, 140, 190, 176], 8, fill=C("#34A853"))
    rr(d, [196, 116, 218, 140], 10, fill=C("#EA4335"))


def g_sapay(d):
    for r in (78, 54):
        arc(d, [128 - r, 118 - r, 128 + r, 118 + r], 215, 325, WHITE, 17)
    poly(d, [(142, 118), (104, 182), (130, 182), (116, 224), (162, 156),
             (134, 156)], C("#FFD200"))


def g_sboard(d):
    rr(d, [36, 66, 220, 190], 20, fill=C("#26262B"),
       outline=C("#6B7280"), width=7)
    for row, y in enumerate((92, 124)):
        for i in range(7):
            rr(d, [54 + i * 22, y, 70 + i * 22, y + 18], 5,
               fill=C("#E5E7EB") if (row + i) % 3 else C("#9CA3AF"))
    rr(d, [54, 156, 86, 174], 5, fill=C("#9CA3AF"))
    rr(d, [94, 156, 162, 174], 5, fill=C("#E5E7EB"))
    rr(d, [170, 156, 202, 174], 5, fill=C("#9CA3AF"))


def g_sclone(d):
    text(d, 128, 132, "W", 158, WHITE, max_w=205)


def g_sfresh_reborn(d):
    text(d, 128, 132, "S", 176, WHITE, max_w=150)


def g_sfresh_pack(d):
    rr(d, [46, 52, 210, 188], 34, outline=WHITE, width=17)
    poly(d, [(78, 186), (66, 226), (122, 196)], WHITE)
    for x in (90, 128, 166):
        circ(d, x, 120, 14, fill=WHITE)


def g_speedtest(d):
    arc(d, [48, 52, 208, 212], 135, 405, WHITE, 22)
    line(d, [(128, 140), (172, 92)], WHITE, 17)
    circ(d, 128, 142, 17, fill=WHITE)


def g_sstiker(d):
    # green sticker with folded corner + smiley
    poly(d, [(64, 44), (176, 44), (212, 84), (196, 212), (56, 212),
             (44, 76)], C("#22C55E"))
    poly(d, [(176, 44), (212, 84), (172, 88)], WHITE)
    circ(d, 104, 118, 13, fill=WHITE)
    circ(d, 156, 118, 13, fill=WHITE)
    arc(d, [88, 122, 172, 186], 20, 160, WHITE, 14)


def g_swift(d):
    # white bold S with ribbon cuts (Swift Backup mark)
    text(d, 128, 130, "S", 184, WHITE, max_w=160)
    line(d, [(82, 102), (176, 88)], C("#5FAE1E"), 10)
    line(d, [(82, 174), (176, 160)], C("#5FAE1E"), 10)


def g_turrit(d):
    # white comet swirl on blue: spiral head + speed tail
    pts = []
    for i in range(81):
        t = i / 80
        a = math.radians(-70 + t * 520)
        r = 72 - t * 44
        pts.append((142 + r * math.cos(a), 128 + r * math.sin(a)))
    line(d, pts, WHITE, 21)
    for i, y in enumerate((88, 118, 148)):
        line(d, [(34, y), (86 - i * 10, y)], WHITE, 16)


def g_viola(d):
    poly(d, [(56, 56), (104, 56), (128, 158), (128, 204), (104, 204)],
         C("#EC4899"))
    poly(d, [(152, 56), (200, 56), (140, 204), (116, 204), (128, 158)],
         C("#F9A8D4"))
    line(d, [(168, 84), (214, 66)], C("#2DD4BF"), 15)


def g_waenhancer(d):
    arc(d, [46, 42, 210, 206], 55, 425, WHITE, 18)
    poly(d, [(68, 184), (50, 226), (108, 204)], WHITE)
    cx, cy = 128, 124
    for i in range(8):
        a = math.radians(i * 45)
        x, y = cx + 44 * math.cos(a), cy + 44 * math.sin(a)
        circ(d, x, y, 15, fill=WHITE)
    circ(d, cx, cy, 42, fill=WHITE)
    circ(d, cx, cy, 19, fill=C("#22A94B"))


def g_chrome_fixed(d):
    # proper Chrome orb: red top, yellow lower-right, green left,
    # blue centre with white ring, no separator spokes
    pieslice(d, [42, 42, 214, 214], 240, 360, fill=C("#EA4335"))
    pieslice(d, [42, 42, 214, 214], 0, 120, fill=C("#FBBC05"))
    pieslice(d, [42, 42, 214, 214], 120, 240, fill=C("#34A853"))
    circ(d, 128, 128, 45, fill=WHITE)
    circ(d, 128, 128, 36, fill=C("#4285F4"))


def g_spotify_fixed(d):
    # Spotify mark: big green disc, three black sound arcs
    circ(d, 128, 128, 88, fill=C("#1ED760"))
    for y, r, w in [(104, 58, 17), (134, 48, 15), (162, 38, 13)]:
        arc(d, [128 - r, y - r + 30, 128 + r, y + r + 30], 200, 340,
            C("#121212"), w)


NEW_ICONS = [
    ("Al-Qur'an Pro", "com.alquran.pro", "#26262B", "#000000", g_alquran),
    ("Alpha", "io.github.vvb2060.magisk", "#14B8A6", "#0E7C86", g_alpha),
    ("APKMirror Installer", "com.apkmirror.helper.prod", "#F97316",
     "#EA580C", g_apkmirror),
    ("Asisten", "com.google.android.apps.googleassistant", "#FFFFFF",
     "#E8EEF7", g_asisten),
    ("Brave", "com.brave.browser", "#FFFFFF", "#FDECE4", g_brave),
    ("DevBox", "com.arbdev.devbox", "#1C1C22", "#000000", g_devbox),
    ("DevCheck", "flar2.devcheck", "#43A047", "#2E7D32", g_devcheck),
    ("DevMCP", "com.arbdevai.devmcp", "#1B2440", "#0B1026", g_devmcp),
    ("DrxTool", "com.arbdevai.drxtool", "#26262B", "#000000", g_drxtool),
    ("File Manager +", "com.alphainventor.filemanager", "#FFFFFF",
     "#FFF3E0", g_filemanager_plus),
    ("Files by Google", "com.google.android.apps.nbu.files", "#FFFFFF",
     "#E8EEF7", g_files_google),
    ("Flow", "com.google.android.apps.labs.whisk", "#26262B", "#000000",
     g_flow),
    ("FR Legends", "com.fengiiley.frlegends", "#3A3F4A", "#14181D",
     g_frlegends),
    ("Gramophone", "org.akanework.gramophone", "#FFF7ED", "#F5E6D3",
     g_gramophone),
    ("HMA-OSS", "org.frknkrc44.hma_oss", "#7C7F5E", "#55583F", g_hma),
    ("KsuWebUI", "io.github.a13e300.ksuwebui", "#FFFFFF", "#ECECEC",
     g_ksuw),
    ("Lite", "com.facebook.lite", "#FFFFFF", "#E7F0FE", g_lite),
    ("Muse", "com.facebook.aura", "#FFFFFF", "#E8EEF7", g_muse),
    ("myIM3", "com.pure.indosat.care", "#FFD200", "#F5A800", g_myim3),
    ("Native Detector", "com.reveny.nativecheck", "#FFAB91", "#FF8A65",
     g_native),
    ("Patch Inti N", "org.lsposed.corepatch", "#14B8A6", "#0E7C86",
     g_patch),
    ("Pawxy", "com.pawxy.browser", "#22C3E6", "#0E9BB5", g_pawxy),
    ("Perekam", "me.fukia.yaoyoro.recorder", "#FFFFFF", "#FDECEA",
     g_perekam),
    ("Sandi", "com.google.android.apps.credentialmanager", "#FFFFFF",
     "#E8EEF7", g_sandi),
    ("SaPay", "com.arbdev.sapay", "#1E6FD9", "#0B4FA8", g_sapay),
    ("Sboard", "com.sahalos.sboard", "#26262B", "#000000", g_sboard),
    ("Sclone Gecko", "com.arbdevai.webclone.gecko", "#26314B", "#141C2E",
     g_sclone),
    ("SFresh Reborn", "com.arbdevai.sfreshreborn", "#14B8A6", "#0E7C3E",
     g_sfresh_reborn),
    ("S Fresh Pack", "com.arbdevai.sfreshpack", "#22C55E", "#15803D",
     g_sfresh_pack),
    ("Speedtest", "org.zwanoo.android.speedtest", "#232946", "#10142B",
     g_speedtest),
    ("Sstiker", "com.arbdevai.sstiker", "#26262B", "#000000", g_sstiker),
    ("Swift Backup", "org.swiftapps.swiftbackup", "#84CC16", "#3E9B1F",
     g_swift),
    ("Turrit", "org.telegram.group", "#2AABEE", "#1B7FC1", g_turrit),
    ("Viola Next", "tipz.viola", "#FFFFFF", "#FCE7F3", g_viola),
    ("Wa Enhancer", "com.wmods.wppenhacer", "#2BE07A", "#12A150",
     g_waenhancer),
]
REDRAW = [
    ("Chrome", "com.android.chrome", "#FFFFFF", "#E8EEF7",
     g_chrome_fixed),
    ("Spotify", "com.spotify.music", "#191414", "#000000",
     g_spotify_fixed),
]
# Same-app/variant aliases to existing pack icons (glyph already matches
# the preview style); no duplicate files.
ALIASES = {
    "com.android.dialer": "com_google_android_dialer",      # Telepon
    "me.fukia.yaoyoro.aperture": "com_android_camera",      # Kamera
    "org.lineageos.etar": "com_android_calendar",           # Kalender
    "me.fukia.yaoyoro.glimpse": "com_android_gallery3d",    # Galeri
    "com.android.messaging": "com_android_mms",             # Perpesanan
    "com.android.fmradio": "com_miui_fmradio",              # Radio FM
    "com.android.documentsui": "com_android_fileexplorer",  # File
    "com.android.stk": "com_android_stk_overlay_miui",      # SIM Toolkit
}
ALIAS_LABELS = {
    "com.android.dialer": "Telepon",
    "me.fukia.yaoyoro.aperture": "Kamera",
    "org.lineageos.etar": "Kalender",
    "me.fukia.yaoyoro.glimpse": "Galeri",
    "com.android.messaging": "Perpesanan",
    "com.android.fmradio": "Radio FM",
    "com.android.documentsui": "File",
    "com.android.stk": "SIM Toolkit",
}
OLD_ALIASES = {"com.ss.android.ugc.trill", "com.canva.editor",
               "com.amazon.mShop.android.shopping", "com.telkomsel.tcash"}
# Launcher activities: real data from the phone (DevMCP app list).
COMPONENTS = {
    'com.alquran.pro': 'com.alquran.pro/com.alquran.pro.MainActivity',
    'io.github.vvb2060.magisk': 'io.github.vvb2060.magisk/com.topjohnwu.magisk.ui.MainActivity',
    'com.apkmirror.helper.prod': 'com.apkmirror.helper.prod/com.apkmirror.presentation.MainActivity',
    'com.google.android.apps.googleassistant': 'com.google.android.apps.googleassistant/com.google.android.apps.googleassistant.AssistantActivity',
    'com.brave.browser': 'com.brave.browser/com.google.android.apps.chrome.Main',
    'com.arbdev.devbox': 'com.arbdev.devbox/com.arbdev.devbox.MainActivity',
    'flar2.devcheck': 'flar2.devcheck/flar2.devcheck.SplashActivity',
    'com.arbdevai.devmcp': 'com.arbdevai.devmcp/com.arbdevai.devmcp.MainActivity',
    'com.arbdevai.drxtool': 'com.arbdevai.drxtool/com.arbdevai.drxtool.MainActivity',
    'com.android.documentsui': 'com.android.documentsui/com.android.documentsui.LauncherActivity',
    'com.alphainventor.filemanager': 'com.alphainventor.filemanager/com.alphainventor.filemanager.activity.MainActivity',
    'com.google.android.apps.nbu.files': 'com.google.android.apps.nbu.files/com.google.android.apps.nbu.files.home.HomeActivity',
    'com.google.android.apps.labs.whisk': 'com.google.android.apps.labs.whisk/com.google.android.apps.labs.whisk.MainActivity',
    'com.fengiiley.frlegends': 'com.fengiiley.frlegends/com.unity3d.player.UnityPlayerActivity',
    'me.fukia.yaoyoro.glimpse': 'me.fukia.yaoyoro.glimpse/org.lineageos.glimpse.MainActivity',
    'org.akanework.gramophone': 'org.akanework.gramophone/org.akanework.gramophone.ui.MainActivity',
    'org.frknkrc44.hma_oss': 'org.frknkrc44.hma_oss/org.frknkrc44.hma_oss.MainActivityLauncher',
    'org.lineageos.etar': 'org.lineageos.etar/com.android.calendar.AllInOneActivity',
    'me.fukia.yaoyoro.aperture': 'me.fukia.yaoyoro.aperture/org.lineageos.aperture.CameraLauncher',
    'io.github.a13e300.ksuwebui': 'io.github.a13e300.ksuwebui/io.github.a13e300.ksuwebui.MainActivity',
    'com.facebook.lite': 'com.facebook.lite/com.facebook.lite.MainActivity',
    'com.facebook.aura': 'com.facebook.aura/com.facebook.aura.main.AuraMainActivity',
    'com.pure.indosat.care': 'com.pure.indosat.care/com.digitral.modules.splash.SplashActivity',
    'com.reveny.nativecheck': 'com.reveny.nativecheck/com.reveny.nativecheck.ui.activity.MainActivity',
    'org.lsposed.corepatch': 'org.lsposed.corepatch/org.lsposed.corepatch.LauncherAlias',
    'com.pawxy.browser': 'com.pawxy.browser/com.pawxy.browser.core.Browser$A',
    'me.fukia.yaoyoro.recorder': 'me.fukia.yaoyoro.recorder/org.lineageos.recorder.RecorderActivity',
    'com.android.messaging': 'com.android.messaging/com.android.messaging.ui.conversationlist.ConversationListActivity',
    'com.android.fmradio': 'com.android.fmradio/com.android.fmradio.FmMainActivity',
    'com.arbdevai.sfreshpack': 'com.arbdevai.sfreshpack/com.arbdevai.sfreshpack.MainActivity',
    'com.google.android.apps.credentialmanager': 'com.google.android.apps.credentialmanager/com.google.android.apps.credentialmanager.launcher.LauncherActivity',
    'com.arbdev.sapay': 'com.arbdev.sapay/com.arbdev.sapay.MainActivity',
    'com.sahalos.sboard': 'com.sahalos.sboard/com.sahalos.sboard.MainActivity',
    'com.arbdevai.webclone.gecko': 'com.arbdevai.webclone.gecko/com.arbdevai.webclone.MainActivity',
    'com.arbdevai.sfreshreborn': 'com.arbdevai.sfreshreborn/com.arbdevai.sfreshreborn.MainActivity',
    'com.android.stk': 'com.android.stk/com.android.stk.StkMain',
    'org.zwanoo.android.speedtest': 'org.zwanoo.android.speedtest/com.ookla.mobile4.screens.main.MainActivity',
    'com.arbdevai.sstiker': 'com.arbdevai.sstiker/com.arbdevai.sstiker.MainActivity',
    'org.swiftapps.swiftbackup': 'org.swiftapps.swiftbackup/org.swiftapps.swiftbackup.intro.IntroActivity',
    'com.android.dialer': 'com.android.dialer/com.android.dialer.main.impl.MainActivity',
    'org.telegram.group': 'org.telegram.group/org.telegram.messenger.DefaultIcon',
    'tipz.viola': 'tipz.viola/tipz.viola.LauncherActivity',
    'com.wmods.wppenhacer': 'com.wmods.wppenhacer/com.wmods.wppenhacer.activities.LauncherActivity',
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


def contact_sheet(entries, icon_map):
    cols, cell = 6, 190
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 30)),
                      (32, 32, 38))
    d = ImageDraw.Draw(sheet)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    f = ImageFont.truetype(font_path, 19)
    for i, (label, pkg) in enumerate(entries):
        x, y = (i % cols) * cell, (i // cols) * (cell + 30)
        icon = Image.open(os.path.join(
            DRAW, icon_map[pkg] + ".webp")).convert("RGBA")
        icon = icon.resize((cell - 18, cell - 18), Image.LANCZOS)
        sheet.paste(icon, (x + 9, y + 9), icon)
        d.text((x + 9, y + cell + 3), label[:24], fill=(255, 255, 255),
               font=f)
    out = os.path.join(ROOT, "docs/contact-sheet-v1.2.0.jpg")
    sheet.save(out, quality=90)
    print("contact sheet", out, sheet.size)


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
    for pkg, name in ALIASES.items():
        assert os.path.exists(os.path.join(DRAW, name + ".webp")), name
        icon_map[pkg] = name
        labels[pkg] = ALIAS_LABELS[pkg]
        print("alias", pkg, "->", name)

    # New/redrawn icons already carry the glass border from render();
    # record them so a rerun of the v1.1.0 baker never double-bakes.
    baked_path = os.path.join(ROOT, "tools/border-baked.json")
    baked = set(json.load(open(baked_path)))
    baked |= {icon_map[p] for _, p, *_ in NEW_ICONS + REDRAW}
    json.dump(sorted(baked), open(baked_path, "w"), indent=1)
    print(f"border-baked recorded: {len(baked)}")

    items = []
    for pkg in sorted(icon_map):
        if "." not in pkg and pkg != "android":
            continue
        if pkg in COMPONENTS:
            items.append((f"ComponentInfo{{{COMPONENTS[pkg]}}}",
                          icon_map[pkg]))
        items.append((pkg, icon_map[pkg]))
    old = open(os.path.join(ROOT, "app/src/main/res/xml/appfilter.xml"),
               encoding="utf-8").read()
    have = {c for c, _ in items}
    for m in re.finditer(
            r'component="(ComponentInfo\{[^"]+\})" drawable="([^"]+)"', old):
        if m.group(1) not in have and m.group(2) in icon_map.values():
            items.append((m.group(1), m.group(2)))
            have.add(m.group(1))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")
    catalog = len(set(icon_map.values()))
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             f'<!-- SFresh Reborn appfilter v1.2.0: {catalog} ikon katalog,',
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

    alias_pkgs = OLD_ALIASES | set(ALIASES)
    seen, order = set(), []
    for pkg in sorted(icon_map,
                      key=lambda p: (p in alias_pkgs,
                                     labels.get(p, p).lower(), p)):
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
    entries = ([(label, pkg) for label, pkg, *_ in NEW_ICONS] +
               [(ALIAS_LABELS[p], p) for p in ALIASES] +
               [(label + " (fix)", pkg) for label, pkg, *_ in REDRAW])
    contact_sheet(entries, icon_map)
    print(f"catalog {len(order)} drawables, icon-map {len(icon_map)} "
          f"entries, {mapped} packages mapped, {len(items)} appfilter items")


if __name__ == "__main__":
    main()
