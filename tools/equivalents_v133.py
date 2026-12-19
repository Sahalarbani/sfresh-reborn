#!/usr/bin/env python3
"""v1.3.3: padanan aset user untuk app terpasang (user: "cari semua
persamaannya", Chrome <- com.mi.globalbrowser contoh eksplisit user).

Hanya yang yakin glyph-nya memang brand/fungsi itu:
- Chrome -> aset Mi Browser (permintaan eksplisit user 2026-12-20)
- Turrit (fork Telegram) -> aset Telegram
- Facebook Lite -> aset Facebook
- CapCut (com.lemon.lvoverseas) -> aset com.lemon.lv (CapCut China,
  logo sama, banner 2027 hilang)
- KsuWebUI -> aset KernelSU (me.weishu.kernelsu, keluarga brand sama)

Kandidat ragu TIDAK diterapkan (user memilih): Asisten ->
com.miui.voiceassist, Sandi -> com.miui.password(s), Gramophone ->
com.miui.player/com.android.music, File Manager + & Files by Google
-> com.android.fileexplorer, Brave/Pawxy/Viola -> aset browser,
Play Store -> com.xiaomi.market, SIM Toolkit -> com.miui.virtualsim
(glyph pesawat, tidak cocok), WhatsApp -> aset user ada tanda +.
Sisa app enhance/gambaranku tidak punya padanan aset (dicek nama
paket + kata kunci di 867 aset).
"""
import json, os, re
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
REMAP = {
 'com.android.chrome': ('com.mi.globalbrowser', 'Chrome'),
 'org.telegram.group': ('org.telegram.messenger', 'Turrit'),
 'com.facebook.lite': ('com.facebook.katana', 'Lite'),
 'com.lemon.lvoverseas': ('com.lemon.lv', 'CapCut'),
 'io.github.a13e300.ksuwebui': ('me.weishu.kernelsu', 'KsuWebUI'),
}

def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    before = {t: icon_map[t] for t in REMAP}
    cols, cell, lab = 3, 150, 40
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
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.3.jpg")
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
                      f"appfilter v1.3.3: {catalog} ikon katalog,", text)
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
