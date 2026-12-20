#!/usr/bin/env python3
"""v1.3.6: koreksi klasifikasi dari flag SYSTEM asli (DevMCP 2026-12-20 18:02).
- tipz.viola SYSTEM /product/app/Viola -> BAWAAN: aset com.allook.browser
- org.akanework.gramophone SYSTEM /product/app/Gramophone -> BAWAAN: aset com.miui.player
- googleassistant TANPA SYSTEM /data/app -> install pribadi: ori diperbagus
- credentialmanager TANPA SYSTEM /data/app -> install pribadi: ori diperbagus
Aturan berjenjang user; dobel harus nol.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enhance_originals_v130 import enhance
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
REFS = os.path.join(os.path.dirname(ROOT), "reference-v130")
ASSET = {  # bawaan -> aset persamaan
 'tipz.viola': ('Viola Next', 'com_allook_browser'),
 'org.akanework.gramophone': ('Gramophone', 'com_miui_player'),
}
RESTORE = {  # install pribadi -> ori enhance
 'com.google.android.apps.googleassistant': 'Asisten',
 'com.google.android.apps.credentialmanager': 'Sandi',
}

def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    mask = Image.open(os.path.join(DRAW, "iconmask.webp")).convert("RGBA")
    border = Image.open(os.path.join(DRAW, "icon_border.webp")).convert("RGBA")
    before, after, labels = {}, {}, {}
    for pkg, (label, drawable) in ASSET.items():
        before[pkg] = Image.open(os.path.join(DRAW, icon_map[pkg] + ".webp")).convert("RGBA")
        icon_map[pkg] = drawable
        after[pkg] = Image.open(os.path.join(DRAW, drawable + ".webp")).convert("RGBA")
        labels[pkg] = label
        print(label, pkg, "-> aset", drawable)
    for pkg, label in RESTORE.items():
        before[pkg] = Image.open(os.path.join(DRAW, icon_map[pkg] + ".webp")).convert("RGBA")
        name = pkg.replace(".", "_")
        im, frac = enhance(os.path.join(REFS, pkg + ".png"), mask.getchannel("A"), border, pkg)
        im.save(os.path.join(DRAW, name + ".webp"), "WEBP", quality=92)
        icon_map[pkg] = name
        after[pkg] = im
        labels[pkg] = label
        print(label, pkg, "-> ori", name, "crop", frac)
    # hapus drawable ori yang tak terpakai lagi
    removed = []
    used = set(icon_map.values())
    for name in ("tipz_viola", "org_akanework_gramophone"):
        if name not in used:
            os.remove(os.path.join(DRAW, name + ".webp")); removed.append(name)
    json.dump(icon_map, open(os.path.join(ROOT, "tools/icon-map.json"), "w"), indent=1, sort_keys=True)
    baked = set(json.load(open(os.path.join(ROOT, "tools/border-baked.json"))))
    baked |= {icon_map[p] for p in RESTORE}
    baked -= set(removed)
    json.dump(sorted(baked), open(os.path.join(ROOT, "tools/border-baked.json"), "w"), indent=1)
    catalog = len(set(icon_map.values()))
    mapped = sum(1 for p in icon_map if "." in p or p == "android")
    changed = {**{p: d for p, (_, d) in ASSET.items()}, **{p: icon_map[p] for p in RESTORE}}
    for rel in ("app/src/main/res/xml/appfilter.xml", "app/src/main/assets/appfilter.xml"):
        path = os.path.join(ROOT, rel); text = open(path, encoding="utf-8").read()
        for pkg, drawable in changed.items():
            text = re.sub(rf'(<item component="{re.escape(pkg)}" drawable=")[^"]+(")', rf'\g<1>{drawable}\g<2>', text)
            text = re.sub(rf'(<item component="ComponentInfo\{{{re.escape(pkg)}/[^"]*" drawable=")[^"]+(")', rf'\g<1>{drawable}\g<2>', text)
        text = re.sub(r"appfilter v[\d.]+: \d+ ikon katalog,", f"appfilter v1.3.6: {catalog} ikon katalog,", text)
        text = re.sub(r"\d+ paket terpetakan", f"{mapped} paket terpetakan", text, count=1)
        open(path, "w", encoding="utf-8").write(text)
    for rel in ("app/src/main/res/xml/drawable.xml", "app/src/main/assets/drawable.xml"):
        path = os.path.join(ROOT, rel); text = open(path, encoding="utf-8").read()
        for name in removed:
            text = re.sub(rf' *<item drawable="{name}"/>\n', "", text)
        add = "".join(f'    <item drawable="{icon_map[p]}"/>\n' for p in sorted(RESTORE) if f'drawable="{icon_map[p]}"' not in text)
        open(path, "w", encoding="utf-8").write(text.replace("</resources>", add + "</resources>"))
    path = os.path.join(ROOT, "app/src/main/assets/icons.txt")
    lines = [l for l in open(path, encoding="utf-8").read().splitlines(True)
             if not any(l.startswith(n + "\t") for n in removed)]
    text = "".join(lines)
    for pkg, label in RESTORE.items():
        if f"{icon_map[pkg]}\t" not in text:
            text += f"{icon_map[pkg]}\t{label}\t{pkg}\n"
    open(path, "w", encoding="utf-8").write(text)
    cols, cell, lab = 4, 150, 40
    sheet = Image.new("RGB", (cols * cell * 2, cell + lab), (24, 20, 38))
    dr = ImageDraw.Draw(sheet)
    notes = {'tipz.viola': 'ori -> aset Allook (bawaan)', 'org.akanework.gramophone': 'ori -> aset MIUI player (bawaan)',
             'com.google.android.apps.googleassistant': 'aset -> ori (install pribadi)',
             'com.google.android.apps.credentialmanager': 'aset -> ori (install pribadi)'}
    for i, pkg in enumerate(sorted(labels, key=lambda p: labels[p])):
        x = i * cell * 2
        for j, im in enumerate((before[pkg], after[pkg])):
            tile = Image.new("RGBA", (cell, cell), (24, 20, 38, 255))
            tile.alpha_composite(im.resize((cell - 16, cell - 16)), (8, 8))
            sheet.paste(tile.convert("RGB"), (x + j * cell, 0))
        dr.text((x + 6, cell + 4), labels[pkg][:30], fill=(255, 255, 255))
        dr.text((x + 6, cell + 20), notes[pkg], fill=(170, 160, 200))
    out = os.path.join(ROOT, "docs/contact-sheet-v1.3.6.jpg")
    sheet.save(out, quality=90)
    print(f"catalog {catalog}, mapped {mapped}, removed {removed}, sheet {out}")

if __name__ == "__main__":
    main()
