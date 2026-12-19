#!/usr/bin/env python3
"""v1.3.0: ganti ikon gambar programatik asisten dengan ikon ORIGINAL
aplikasi yang cuma diperbagus (koreksi user 2026-12-20: aset tema =
ikon ori diperbagus, glyph JANGAN dirombak).

Input : folder ikon ori 192px hasil ekstraksi DevMCP (argumen 1,
        default ../reference-v130 di luar repo, TIDAK di-commit mentah).
Output: WebP 256px di drawable-nodpi + appfilter/drawable/icons.txt/
        icon-map diperbarui + contact sheet sebelum vs sesudah.

Enhancement saja: crop tengah (glyph adaptive icon ada di safe zone,
jadi tile terasa penuh), saturasi +15%, kontras +5%, highlight glossy
halus di atas, bayangan dalam halus di bawah, border glass aset user
(icon_border) ditempel, mask squircle iconmask. Bentuk/warna glyph
tidak diubah.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
REFS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(ROOT), "reference-v130")

# package -> label (dari daftar aplikasi terpasang HP pengembang)
FIX = {
    "com.alphainventor.filemanager": "File Manager +",
    "com.alquran.pro": "Al-Qur'an Pro",
    "com.android.chrome": "Chrome",
    "com.android.dialer": "Telepon",
    "com.android.documentsui": "File",
    "com.android.fmradio": "Radio FM",
    "com.android.messaging": "Perpesanan",
    "com.android.stk": "SIM Toolkit",
    "com.android.vending": "Google Play Store",
    "com.apkmirror.helper.prod": "APKMirror Installer",
    "com.arbdev.devbox": "DevBox (Root)",
    "com.arbdev.sapay": "SaPay",
    "com.arbdevai.devmcp": "DevMCP",
    "com.arbdevai.drxtool": "DrxTool",
    "com.arbdevai.sfreshpack": "S Fresh Pack",
    "com.arbdevai.sfreshreborn": "SFresh Reborn",
    "com.arbdevai.sstiker": "Sstiker",
    "com.arbdevai.webclone.gecko": "Sclone Gecko",
    "com.brave.browser": "Brave",
    "com.discord": "Discord",
    "com.facebook.aura": "Muse",
    "com.facebook.lite": "Lite",
    "com.fengiiley.frlegends": "FR Legends",
    "com.gojek.gopay": "GoPay",
    "com.google.android.apps.credentialmanager": "Sandi",
    "com.google.android.apps.googleassistant": "Asisten",
    "com.google.android.apps.labs.whisk": "Flow",
    "com.google.android.apps.nbu.files": "Files by Google",
    "com.icon.pln123": "PLN Mobile",
    "com.lemon.lvoverseas": "CapCut",
    "com.mobile.legends": "Mobile Legends",
    "com.pawxy.browser": "Pawxy",
    "com.pinterest": "Pinterest",
    "com.pure.indosat.care": "myIM3",
    "com.reveny.nativecheck": "Native Detector",
    "com.roblox.client": "Roblox",
    "com.sahalos.sboard": "Sboard",
    "com.whatsapp": "WhatsApp",
    "com.wmods.wppenhacer": "Wa Enhancer",
    "flar2.devcheck": "DevCheck",
    "io.github.a13e300.ksuwebui": "KsuWebUI",
    "io.github.vvb2060.magisk": "Alpha",
    "me.fukia.yaoyoro.aperture": "Kamera",
    "me.fukia.yaoyoro.glimpse": "Galeri",
    "me.fukia.yaoyoro.recorder": "Perekam",
    "org.akanework.gramophone": "Gramophone",
    "org.frknkrc44.hma_oss": "HMA-OSS",
    "org.lineageos.etar": "Kalender",
    "org.lsposed.corepatch": "Patch Inti N",
    "org.swiftapps.swiftbackup": "Swift Backup",
    "org.telegram.group": "Turrit",
    "org.zwanoo.android.speedtest": "Speedtest",
    "tipz.viola": "Viola Next",
}
# 8 alias v1.2.0: sekarang dapat ikon ori sendiri, bukan alias lagi.
ALIASES = {
    "com.android.dialer", "me.fukia.yaoyoro.aperture", "org.lineageos.etar",
    "me.fukia.yaoyoro.glimpse", "com.android.messaging",
    "com.android.fmradio", "com.android.documentsui", "com.android.stk",
}


CROP_OVERRIDE = {"org.frknkrc44.hma_oss": 0.90, "com.arbdev.devbox": 0.88}


def crop_frac(im, pkg=None):
    if pkg in CROP_OVERRIDE:
        return CROP_OVERRIDE[pkg]
    """Artwork penuh sampai tepi -> crop tipis; latar polos -> crop
    lebih dalam supaya glyph membesar seperti aset tema."""
    px = im.convert("RGB")
    w, h = px.size
    corner = px.getpixel((2, 2))
    diffs = []
    for x in range(0, w, 8):
        for y in (2, h - 3):
            p = px.getpixel((x, y))
            diffs.append(sum(abs(p[i] - corner[i]) for i in range(3)))
    for y in range(0, h, 8):
        for x in (2, w - 3):
            p = px.getpixel((x, y))
            diffs.append(sum(abs(p[i] - corner[i]) for i in range(3)))
    varied = sum(1 for d in diffs if d > 90) / len(diffs)
    return 0.96 if varied > 0.25 else 0.76


def gradient_overlay(top_alpha, bottom_alpha):
    ov = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(256):
        if y < 128:
            a = int(top_alpha * (1 - y / 128) ** 1.6)
            d.line([(0, y), (255, y)], fill=(255, 255, 255, a))
        else:
            a = int(bottom_alpha * ((y - 128) / 128) ** 2)
            d.line([(0, y), (255, y)], fill=(0, 0, 0, a))
    return ov


def enhance(src, mask_alpha, border, pkg=None):
    im = Image.open(src).convert("RGBA")
    frac = crop_frac(im, pkg)
    w, h = im.size
    cw, ch = int(w * frac), int(h * frac)
    im = im.crop(((w - cw) // 2, (h - ch) // 2,
                  (w + cw) // 2, (h + ch) // 2))
    im = im.resize((256, 256), Image.LANCZOS)
    rgb = im.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(1.15)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.10)
    im = rgb.convert("RGBA")
    im.alpha_composite(gradient_overlay(30, 24))
    im.putalpha(mask_alpha)
    im.alpha_composite(border)
    return im, frac


def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    mask = Image.open(os.path.join(DRAW, "iconmask.webp")).convert("RGBA")
    border = Image.open(os.path.join(DRAW, "icon_border.webp")).convert("RGBA")
    before, after = {}, {}
    for pkg, label in sorted(FIX.items(), key=lambda kv: kv[1].lower()):
        src = os.path.join(REFS, pkg + ".png")
        if not os.path.exists(src):
            raise SystemExit(f"ikon ori tidak ada: {src}")
        old_name = icon_map[pkg]
        before[pkg] = Image.open(
            os.path.join(DRAW, old_name + ".webp")).convert("RGBA")
        name = pkg.replace(".", "_") if pkg in ALIASES else old_name
        im, frac = enhance(src, mask.getchannel("A"), border, pkg)
        im.save(os.path.join(DRAW, name + ".webp"), "WEBP", quality=92)
        icon_map[pkg] = name
        after[pkg] = im
        print(f"{label:22s} {pkg:48s} -> {name} crop {frac}")

    json.dump(icon_map, open(os.path.join(ROOT, "tools/icon-map.json"), "w"),
              indent=1, sort_keys=True)
    baked_path = os.path.join(ROOT, "tools/border-baked.json")
    baked = set(json.load(open(baked_path)))
    baked |= {icon_map[p] for p in FIX}
    json.dump(sorted(baked), open(baked_path, "w"), indent=1)

    catalog = len(set(icon_map.values()))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")
    # appfilter: ganti drawable 8 alias + header versi/jumlah.
    for rel in ("app/src/main/res/xml/appfilter.xml",
                "app/src/main/assets/appfilter.xml"):
        path = os.path.join(ROOT, rel)
        text = open(path, encoding="utf-8").read()
        for pkg in ALIASES:
            text = re.sub(
                r'(component="(?:ComponentInfo\{' + re.escape(pkg) +
                r'/[^"]+\}|' + re.escape(pkg) + r')" drawable=")[^"]+(")',
                r"\g<1>" + icon_map[pkg] + r"\g<2>", text)
        text = re.sub(r"appfilter v[\d.]+: \d+ ikon katalog,",
                      f"appfilter v1.3.0: {catalog} ikon katalog,", text)
        text = re.sub(r"\d+ paket terpetakan",
                      f"{mapped} paket terpetakan", text, count=1)
        open(path, "w", encoding="utf-8").write(text)
    # drawable.xml + icons.txt: tambah 8 ikon alias yang kini berdiri sendiri.
    for rel in ("app/src/main/res/xml/drawable.xml",
                "app/src/main/assets/drawable.xml"):
        path = os.path.join(ROOT, rel)
        text = open(path, encoding="utf-8").read()
        add = "".join(f'    <item drawable="{icon_map[p]}"/>\n'
                      for p in sorted(ALIASES)
                      if f'drawable="{icon_map[p]}"' not in text)
        open(path, "w", encoding="utf-8").write(
            text.replace("</resources>", add + "</resources>"))
    icons_path = os.path.join(ROOT, "app/src/main/assets/icons.txt")
    lines = open(icons_path, encoding="utf-8").read()
    for pkg in sorted(ALIASES):
        if f"{icon_map[pkg]}\t" not in lines:
            lines += f"{icon_map[pkg]}\t{FIX[pkg]}\t{pkg}\n"
    open(icons_path, "w", encoding="utf-8").write(lines)

    # Contact sheet sebelum (kiri) vs sesudah (kanan) per aplikasi.
    pkgs = sorted(FIX, key=lambda p: FIX[p].lower())
    cols, cell, lab = 6, 150, 34
    rows = (len(pkgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell * 2, rows * (cell + lab)),
                      (24, 20, 38))
    d = ImageDraw.Draw(sheet)
    for i, pkg in enumerate(pkgs):
        x = (i % cols) * cell * 2
        y = (i // cols) * (cell + lab)
        for j, im in enumerate((before[pkg], after[pkg])):
            tile = Image.new("RGBA", (cell, cell), (24, 20, 38, 255))
            tile.alpha_composite(im.resize((cell - 16, cell - 16)), (8, 8))
            sheet.paste(tile.convert("RGB"), (x + j * cell, y))
        d.text((x + 8, y + cell + 4), FIX[pkg][:26], fill=(255, 255, 255))
        d.text((x + 8, y + cell + 18), "sebelum -> sesudah (ori)",
               fill=(170, 160, 200))
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.0.jpg")
    sheet.save(out, quality=90)
    print(f"catalog {catalog}, mapped {mapped}, contact sheet {out}")


if __name__ == "__main__":
    main()
