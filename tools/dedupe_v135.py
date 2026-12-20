#!/usr/bin/env python3
"""v1.3.5: bedakan ikon dobel, aturan berjenjang user 2026-12-20 17:57-17:59.
1. Paket sendiri ada di aset user -> aset itu.
2. Bawaan tanpa aset sendiri -> aset persamaan fungsi.
3. Install pribadi tanpa aset sendiri -> ikon original diperbagus.
Pengecualian: Chrome <- com.mi.globalbrowser (permintaan user).
Persamaan brand persis (Turrit/FB Lite/CapCut/KsuWebUI) dipertahankan:
glyph logo brand itu sendiri dan tidak dobel di drawer.
Kalender Etar & Perpesanan: bawaan, tapi aset persamaannya identik
dengan Google Calendar/Message yang punya aset sendiri (jenjang 1),
alternatif aset lain ber-Mandarin/identik -> balik ori demi beda.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enhance_originals_v130 import enhance
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
REFS = os.path.join(os.path.dirname(ROOT), "reference-v130")
RESTORE = {
 'com.brave.browser': 'Brave',
 'com.pawxy.browser': 'Pawxy',
 'tipz.viola': 'Viola Next',
 'org.akanework.gramophone': 'Gramophone',
 'com.alphainventor.filemanager': 'File Manager +',
 'com.google.android.apps.nbu.files': 'Files by Google',
 'org.lineageos.etar': 'Kalender (Etar)',
 'com.android.messaging': 'Perpesanan',
}

def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    mask = Image.open(os.path.join(DRAW, "iconmask.webp")).convert("RGBA")
    border = Image.open(os.path.join(DRAW, "icon_border.webp")).convert("RGBA")
    before, after = {}, {}
    for pkg, label in RESTORE.items():
        before[pkg] = Image.open(os.path.join(DRAW, icon_map[pkg] + ".webp")).convert("RGBA")
        name = pkg.replace(".", "_")
        im, frac = enhance(os.path.join(REFS, pkg + ".png"), mask.getchannel("A"), border, pkg)
        im.save(os.path.join(DRAW, name + ".webp"), "WEBP", quality=92)
        icon_map[pkg] = name
        after[pkg] = im
        print(label, pkg, "->", name, "crop", frac)
    json.dump(icon_map, open(os.path.join(ROOT, "tools/icon-map.json"), "w"), indent=1, sort_keys=True)
    baked = set(json.load(open(os.path.join(ROOT, "tools/border-baked.json"))))
    baked |= {icon_map[p] for p in RESTORE}
    json.dump(sorted(baked), open(os.path.join(ROOT, "tools/border-baked.json"), "w"), indent=1)
    catalog = len(set(icon_map.values()))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")
    for rel in ("app/src/main/res/xml/appfilter.xml", "app/src/main/assets/appfilter.xml"):
        path = os.path.join(ROOT, rel); text = open(path, encoding="utf-8").read()
        for pkg in RESTORE:
            text = re.sub(rf'(<item component="{re.escape(pkg)}" drawable=")[^"]+(")', rf'\g<1>{icon_map[pkg]}\g<2>', text)
            text = re.sub(rf'(<item component="ComponentInfo\{{{re.escape(pkg)}/[^"]*" drawable=")[^"]+(")', rf'\g<1>{icon_map[pkg]}\g<2>', text)
        text = re.sub(r"appfilter v[\d.]+: \d+ ikon katalog,", f"appfilter v1.3.5: {catalog} ikon katalog,", text)
        text = re.sub(r"\d+ paket terpetakan", f"{mapped} paket terpetakan", text, count=1)
        open(path, "w", encoding="utf-8").write(text)
    for rel in ("app/src/main/res/xml/drawable.xml", "app/src/main/assets/drawable.xml"):
        path = os.path.join(ROOT, rel); text = open(path, encoding="utf-8").read()
        add = "".join(f'    <item drawable="{icon_map[p]}"/>\n' for p in sorted(RESTORE) if f'drawable="{icon_map[p]}"' not in text)
        open(path, "w", encoding="utf-8").write(text.replace("</resources>", add + "</resources>"))
    path = os.path.join(ROOT, "app/src/main/assets/icons.txt")
    lines = open(path, encoding="utf-8").read()
    for pkg, label in RESTORE.items():
        if f"{icon_map[pkg]}\t" not in lines:
            lines += f"{icon_map[pkg]}\t{label}\t{pkg}\n"
    open(path, "w", encoding="utf-8").write(lines)
    cols, cell, lab = 4, 150, 40
    rows = (len(RESTORE) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell * 2, rows * (cell + lab)), (24, 20, 38))
    dr = ImageDraw.Draw(sheet)
    for i, (pkg, label) in enumerate(sorted(RESTORE.items(), key=lambda kv: kv[1])):
        x, y = (i % cols) * cell * 2, (i // cols) * (cell + lab)
        for j, im in enumerate((before[pkg], after[pkg])):
            tile = Image.new("RGBA", (cell, cell), (24, 20, 38, 255))
            tile.alpha_composite(im.resize((cell - 16, cell - 16)), (8, 8))
            sheet.paste(tile.convert("RGB"), (x + j * cell, y))
        dr.text((x + 6, y + cell + 4), label[:30], fill=(255, 255, 255))
        dr.text((x + 6, y + cell + 20), "aset dobel -> ori enhance", fill=(170, 160, 200))
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.5.jpg")
    sheet.save(out, quality=90)
    print(f"restore {len(RESTORE)}, catalog {catalog}, mapped {mapped}, sheet {out}")

if __name__ == "__main__":
    main()
