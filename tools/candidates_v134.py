#!/usr/bin/env python3
"""v1.3.4: semua kandidat ragu diterapkan (user memilih
"Terapkan semua kandidat ragu itu" 2026-12-20 04:45 WIB).

Pilihan visual terverifikasi dari contact sheet aset:
- Sandi <- com.miui.password (identik dgn passwords: 3 kunci warna)
- Gramophone <- com.miui.player (identik dgn com.android.music: not hitam)
- Browser: globalbrowser == com.android.browser (kompas sama persis),
  jadi Brave <- com.mi.globalbrowser, Pawxy <- com.android.browser,
  Viola <- com.allook.browser (huruf A gradasi, beda dari Chrome).
WhatsApp tidak termasuk (aset user ada tanda +).
"""
import json, os, re
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
REMAP = {
 'com.google.android.apps.googleassistant': ('com.miui.voiceassist', 'Asisten'),
 'com.google.android.apps.credentialmanager': ('com.miui.password', 'Sandi'),
 'org.akanework.gramophone': ('com.miui.player', 'Gramophone'),
 'com.alphainventor.filemanager': ('com.android.fileexplorer', 'File Manager +'),
 'com.google.android.apps.nbu.files': ('com.android.fileexplorer', 'Files by Google'),
 'com.brave.browser': ('com.mi.globalbrowser', 'Brave'),
 'com.pawxy.browser': ('com.android.browser', 'Pawxy'),
 'tipz.viola': ('com.allook.browser', 'Viola Next'),
 'com.android.vending': ('com.xiaomi.market', 'Play Store'),
 'com.android.stk': ('com.miui.virtualsim', 'SIM Toolkit'),
}

def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    before = {t: icon_map[t] for t in REMAP}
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
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.4.jpg")
    sheet.save(out, quality=90)

    removed = []
    for t, (src, _l) in REMAP.items():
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
            text = re.sub(
                rf'(<item component="ComponentInfo\{{{re.escape(t)}/[^"]*" drawable=")[^"]+(")',
                rf'\g<1>{icon_map[t]}\g<2>', text)
        text = re.sub(r"appfilter v[\d.]+: \d+ ikon katalog,",
                      f"appfilter v1.3.4: {catalog} ikon katalog,", text)
        text = re.sub(r"\d+ paket terpetakan",
                      f"{mapped} paket terpetakan", text, count=1)
        open(path, "w", encoding="utf-8").write(text)
    for rel in ("app/src/main/res/xml/drawable.xml",
                "app/src/main/assets/drawable.xml"):
        path = os.path.join(ROOT, rel)
        lines = [l for l in open(path, encoding="utf-8").read().splitlines(keepends=True)
                 if not any(f'drawable="{r}"' in l for r in removed)]
        open(path, "w", encoding="utf-8").write("".join(lines))
    path = os.path.join(ROOT, "app/src/main/assets/icons.txt")
    lines = [l for l in open(path, encoding="utf-8").read().splitlines(keepends=True)
             if l.split("\t")[0] not in removed]
    open(path, "w", encoding="utf-8").write("".join(lines))
    print(f"remap {len(REMAP)}, dihapus {removed}, catalog {catalog}, "
          f"mapped {mapped}, sheet {out}")

if __name__ == "__main__":
    main()
