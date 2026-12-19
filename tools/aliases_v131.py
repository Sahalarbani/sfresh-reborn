#!/usr/bin/env python3
"""v1.3.1: manfaatkan aset user yang sudah di pack sebagai alias sah.

Audit 2026-12-20: 867 aset user semua sudah masuk pack; 847 terpetakan
ke paketnya sendiri, 20 aset tema non-app di katalog. Yang belum
kepakai adalah cakupan aliasnya: varian aplikasi sama dan aplikasi
sistem sefungsi vendor lain yang glyph fungsinya sama. Alias di bawah
hanya yang beralasan kuat; glyph generik asal mirip TIDAK dipakai.

Juga: PUBG Mobile (com.tencent.ig) ikon gambar programatik diganti
aset user com.tencent.tmgp.pubgmhd (PUBG Mobile versi China, artwork
asli), dan WhatsApp Business diganti ikon WhatsApp ori v1.3.0 + badge B.
32 ikon gambar lain tidak punya aset user (dicek nama paketnya), tetap.
"""
import json, os, re, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")

# target -> (sumber aset user, alasan)
ALIASES = {
 'com.instagram.lite': ('com.instagram.android', 'Instagram Lite, logo sama'),
 'com.facebook.mlite': ('com.facebook.orca', 'Messenger Lite, logo Messenger sama'),
 'org.telegram.messenger.beta': ('org.telegram.messenger', 'Telegram beta'),
 'org.thunderdog.challegram': ('org.telegram.messenger', 'Telegram X resmi'),
 'com.microsoft.emmx.beta': ('com.microsoft.emmx', 'Edge beta'),
 'com.microsoft.emmx.dev': ('com.microsoft.emmx', 'Edge dev'),
 'com.microsoft.emmx.canary': ('com.microsoft.emmx', 'Edge canary'),
 'org.lineageos.jelly': ('com.android.browser', 'browser LineageOS'),
 'org.lineageos.recorder': ('com.android.soundrecorder', 'perekam LineageOS'),
 'org.lineageos.eleven': ('com.android.music', 'musik LineageOS'),
 'org.lineageos.aperture': ('com.android.camera', 'kamera LineageOS'),
 'org.lineageos.glimpse': ('com.android.gallery3d', 'galeri LineageOS'),
 'com.android.camera2': ('com.android.camera', 'kamera AOSP'),
 'com.google.android.calculator': ('com.android.calculator2', 'kalkulator Google'),
 'com.google.android.deskclock': ('com.android.deskclock', 'jam Google'),
 'com.samsung.android.dialer': ('com.google.android.dialer', 'telepon Samsung'),
 'com.samsung.android.contacts': ('com.google.android.contacts', 'kontak Samsung'),
 'com.sec.android.app.camera': ('com.android.camera', 'kamera Samsung'),
 'com.sec.android.gallery3d': ('com.android.gallery3d', 'galeri Samsung'),
 'com.samsung.android.calendar': ('com.google.android.calendar', 'kalender Samsung'),
 'com.sec.android.app.clockpackage': ('com.android.deskclock', 'jam Samsung'),
 'com.sec.android.app.myfiles': ('com.android.fileexplorer', 'file Samsung'),
 'com.samsung.android.messaging': ('com.google.android.apps.messaging', 'pesan Samsung'),
 'com.samsung.android.app.notes': ('com.miui.notes', 'catatan Samsung'),
 'com.sec.android.app.popupcalculator': ('com.android.calculator2', 'kalkulator Samsung'),
 'com.samsung.android.email.provider': ('com.android.email', 'email Samsung'),
 'com.samsung.android.app.sbrowser': ('com.android.browser', 'browser Samsung'),
 'com.oppo.camera': ('com.android.camera', 'kamera OPPO'),
 'com.coloros.gallery3d': ('com.android.gallery3d', 'galeri ColorOS'),
 'com.coloros.calculator': ('com.android.calculator2', 'kalkulator ColorOS'),
 'com.coloros.filemanager': ('com.android.fileexplorer', 'file ColorOS'),
 'com.coloros.soundrecorder': ('com.android.soundrecorder', 'perekam ColorOS'),
 'com.coloros.weather2': ('com.miui.weather2', 'cuaca ColorOS'),
 'com.coloros.notes': ('com.miui.notes', 'catatan ColorOS'),
 'com.coloros.clock': ('com.android.deskclock', 'jam ColorOS'),
 'com.coloros.calendar': ('com.google.android.calendar', 'kalender ColorOS'),
 'com.coloros.mms': ('com.google.android.apps.messaging', 'pesan ColorOS'),
 'com.coloros.contacts': ('com.google.android.contacts', 'kontak ColorOS'),
 'com.coloros.dialer': ('com.google.android.dialer', 'telepon ColorOS'),
 'com.vivo.gallery': ('com.android.gallery3d', 'galeri vivo'),
 'com.vivo.calculator': ('com.android.calculator2', 'kalkulator vivo'),
 'com.vivo.weather': ('com.miui.weather2', 'cuaca vivo'),
 'com.vivo.note': ('com.miui.notes', 'catatan vivo'),
 'com.vivo.soundrecorder': ('com.android.soundrecorder', 'perekam vivo'),
 'com.vivo.filemanager': ('com.android.fileexplorer', 'file vivo'),
 'com.bbk.calendar': ('com.google.android.calendar', 'kalender vivo'),
 'com.bbk.theme': ('com.android.thememanager', 'tema vivo'),
 'com.transsion.calculator': ('com.android.calculator2', 'kalkulator Transsion'),
 'com.transsion.filemanager': ('com.android.fileexplorer', 'file Transsion'),
 'com.transsion.gallery': ('com.android.gallery3d', 'galeri Transsion'),
 'com.transsion.soundrecorder': ('com.android.soundrecorder', 'perekam Transsion'),
 'com.transsion.weather': ('com.miui.weather2', 'cuaca Transsion'),
 'com.transsion.clock': ('com.android.deskclock', 'jam Transsion'),
 'com.transsion.calendar': ('com.google.android.calendar', 'kalender Transsion'),
 'com.transsion.notes': ('com.miui.notes', 'catatan Transsion'),
 'com.miui.personalassistant': ('com.miui.voiceassist', 'asisten MIUI'),
}

def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    # PUBG: ganti gambar programatik dengan aset user (sudah terproses sama)
    shutil.copyfile(os.path.join(DRAW, icon_map["com.tencent.tmgp.pubgmhd"] + ".webp"),
                    os.path.join(DRAW, icon_map["com.tencent.ig"] + ".webp"))
    # WhatsApp Business: ikon WhatsApp ori v1.3.0 + badge B
    wa = Image.open(os.path.join(DRAW, icon_map["com.whatsapp"] + ".webp")).convert("RGBA")
    d = ImageDraw.Draw(wa)
    d.ellipse([168, 168, 248, 248], fill=(18, 140, 126, 255),
              outline=(255, 255, 255, 255), width=6)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
    except Exception:
        font = ImageFont.load_default()
    d.text((208, 208), "B", font=font, fill=(255, 255, 255, 255), anchor="mm")
    wa.save(os.path.join(DRAW, icon_map["com.whatsapp.w4b"] + ".webp"), "WEBP", quality=92)

    added = {}
    for target, (src, _reason) in sorted(ALIASES.items()):
        if target in icon_map:
            continue
        icon_map[target] = icon_map[src]
        added[target] = src
    json.dump(icon_map, open(os.path.join(ROOT, "tools/icon-map.json"), "w"),
              indent=1, sort_keys=True)
    catalog = len(set(icon_map.values()))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")
    for rel in ("app/src/main/res/xml/appfilter.xml",
                "app/src/main/assets/appfilter.xml"):
        path = os.path.join(ROOT, rel)
        text = open(path, encoding="utf-8").read()
        add = "".join(
            f'    <item component="{t}" drawable="{icon_map[t]}"/>\n'
            for t in sorted(added) if f'component="{t}"' not in text)
        text = text.replace("</resources>", add + "</resources>")
        text = re.sub(r"appfilter v[\d.]+: \d+ ikon katalog,",
                      f"appfilter v1.3.1: {catalog} ikon katalog,", text)
        text = re.sub(r"\d+ paket terpetakan",
                      f"{mapped} paket terpetakan", text, count=1)
        open(path, "w", encoding="utf-8").write(text)

    # contact sheet alias baru + 2 pengganti
    entries = [(t, s) for t, (s, _r) in sorted(ALIASES.items())]
    entries += [("com.tencent.ig", "com.tencent.tmgp.pubgmhd"),
                ("com.whatsapp.w4b", "com.whatsapp")]
    cols, cell, lab = 6, 150, 40
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + lab)), (24, 20, 38))
    dr = ImageDraw.Draw(sheet)
    for i, (t, s) in enumerate(entries):
        x, y = (i % cols) * cell, (i // cols) * (cell + lab)
        im = Image.open(os.path.join(DRAW, icon_map[t] + ".webp")).convert("RGBA")
        tile = Image.new("RGBA", (cell, cell), (24, 20, 38, 255))
        tile.alpha_composite(im.resize((cell - 16, cell - 16)), (8, 8))
        sheet.paste(tile.convert("RGB"), (x, y))
        dr.text((x + 6, y + cell + 4), t[:30], fill=(255, 255, 255))
        dr.text((x + 6, y + cell + 20), ("<- " + s)[:30], fill=(170, 160, 200))
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.1.jpg")
    sheet.save(out, quality=90)
    print(f"alias baru {len(added)}, catalog {catalog}, mapped {mapped}, sheet {out}")

if __name__ == "__main__":
    main()
