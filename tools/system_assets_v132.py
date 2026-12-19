#!/usr/bin/env python3
"""v1.3.2: aplikasi sistem generik pakai ASET USER sfresh/sfresh.

Permintaan user 2026-12-20: "perekam kamera dll pake aset gw dari
sfresh/sfresh". Di v1.3.0 app sistem terpasang diganti ikon original
HP diperbagus; sekarang yang ada padanan fungsinya di aset user
dialihkan ke drawable aset itu (border glass sudah baked).

Sudah aset user sejak awal (tidak diubah): jam com.android.deskclock,
kalkulator com.android.calculator2, kontak com.android.contacts,
pengaturan com.android.settings, browser Jelly -> com.android.browser,
musik Eleven -> com.android.music, alias LineageOS recorder/aperture/
glimpse, kamera AOSP, kalkulator/jam Google, alias vendor v1.3.1.

Tidak diganti: SIM Toolkit (tidak ada aset SIM), Gramophone &
File Manager + & Files by Google & Sandi (brand spesifik, bukan
generik), app berbrand lain. App sistem terpasang tanpa padanan aset:
wallpaper, keyboard LatinIME, bluetooth, packageinstaller, emergency,
healthconnect, credentialmanager sistem, backgrounds, htmlviewer,
printspooler, storagemanager, seedvault, profiles, phone, launcher3.
"""
import json, os, re
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")

# target -> (aset user, label)
REMAP = {
 'me.fukia.yaoyoro.aperture': ('com.android.camera', 'Kamera'),
 'me.fukia.yaoyoro.recorder': ('com.android.soundrecorder', 'Perekam'),
 'me.fukia.yaoyoro.glimpse': ('com.android.gallery3d', 'Galeri'),
 'org.lineageos.etar': ('com.google.android.calendar', 'Kalender'),
 'com.android.dialer': ('com.google.android.dialer', 'Telepon'),
 'com.android.messaging': ('com.google.android.apps.messaging', 'Pesan'),
 'com.android.documentsui': ('com.android.fileexplorer', 'File'),
 'com.android.fmradio': ('com.miui.fm', 'Radio FM'),
}

def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    before = {t: icon_map[t] for t in REMAP}

    # contact sheet sebelum -> sesudah (sebelum file lama dihapus)
    cols, cell, lab = 4, 150, 40
    rows = (len(REMAP) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell * 2, rows * (cell + lab)), (24, 20, 38))
    dr = ImageDraw.Draw(sheet)
    for i, (t, (src, label)) in enumerate(sorted(REMAP.items())):
        x, y = (i % cols) * cell * 2, (i // cols) * (cell + lab)
        for j, name in enumerate((before[t], icon_map[src])):
            im = Image.open(os.path.join(DRAW, name + ".webp")).convert("RGBA")
            tile = Image.new("RGBA", (cell, cell), (24, 20, 38, 255))
            tile.alpha_composite(im.resize((cell - 16, cell - 16)), (8, 8))
            sheet.paste(tile.convert("RGB"), (x + j * cell, y))
        dr.text((x + 6, y + cell + 4), f"{label}: {t}"[:44], fill=(255, 255, 255))
        dr.text((x + 6, y + cell + 20), f"ori HP -> aset {src}"[:44],
                fill=(170, 160, 200))
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.2.jpg")
    sheet.save(out, quality=90)

    removed = []
    for t, (src, _label) in REMAP.items():
        old = icon_map[t]
        icon_map[t] = icon_map[src]
        if old not in icon_map.values():
            removed.append(old)
            os.remove(os.path.join(DRAW, old + ".webp"))
    json.dump(icon_map, open(os.path.join(ROOT, "tools/icon-map.json"), "w"),
              indent=1, sort_keys=True)
    catalog = len(set(icon_map.values()))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")

    for rel in ("app/src/main/res/xml/appfilter.xml",
                "app/src/main/assets/appfilter.xml"):
        path = os.path.join(ROOT, rel)
        text = open(path, encoding="utf-8").read()
        for t in REMAP:
            text = re.sub(rf'(<item component="{re.escape(t)}" drawable=")[^"]+(")',
                          rf'\g<1>{icon_map[t]}\g<2>', text)
            # ComponentInfo{target/...} ikut drawable baru
            text = re.sub(
                rf'(<item component="ComponentInfo\{{{re.escape(t)}/[^"]*" drawable=")[^"]+(")',
                rf'\g<1>{icon_map[t]}\g<2>', text)
        text = re.sub(r"appfilter v[\d.]+: \d+ ikon katalog,",
                      f"appfilter v1.3.2: {catalog} ikon katalog,", text)
        text = re.sub(r"\d+ paket terpetakan",
                      f"{mapped} paket terpetakan", text, count=1)
        open(path, "w", encoding="utf-8").write(text)

    for rel in ("app/src/main/res/xml/drawable.xml",
                "app/src/main/assets/drawable.xml"):
        path = os.path.join(ROOT, rel)
        lines = open(path, encoding="utf-8").read().splitlines(keepends=True)
        lines = [l for l in lines
                 if not any(f'drawable="{r}"' in l for r in removed)]
        open(path, "w", encoding="utf-8").write("".join(lines))

    path = os.path.join(ROOT, "app/src/main/assets/icons.txt")
    lines = open(path, encoding="utf-8").read().splitlines(keepends=True)
    lines = [l for l in lines if l.split("\t")[0] not in removed]
    open(path, "w", encoding="utf-8").write("".join(lines))

    print(f"remap {len(REMAP)}, drawable ori dihapus {removed}, "
          f"catalog {catalog}, mapped {mapped}, sheet {out}")

if __name__ == "__main__":
    main()
