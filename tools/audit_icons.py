#!/usr/bin/env python3
"""Audit SFresh Reborn: icon map vs drawables vs appfilter vs permissions.

Fails (exit 1) when:
- tools/icon-map.json entries != icon WebP files in drawable-nodpi
  (masking assets iconback_*/iconmask/iconupon excluded),
- any icon is not 256x256,
- res/xml/appfilter.xml and assets/appfilter.xml differ,
- a mapped package has no appfilter item, or an item drawable is missing,
- drawable.xml / icons.txt reference a missing drawable,
- AndroidManifest declares anything but INTERNET +
  REQUEST_INSTALL_PACKAGES (the in-app-update pair).
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAWABLES = os.path.join(ROOT, "app/src/main/res/drawable-nodpi")
MASKING = ("iconback_", "iconmask", "iconupon", "ic_launcher")


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def main():
    icon_map = json.load(open(os.path.join(ROOT, "tools/icon-map.json")))
    files = {os.path.splitext(f)[0]: f for f in os.listdir(DRAWABLES)}
    icons = {n: f for n, f in files.items()
             if not n.startswith(MASKING)}
    if set(icon_map.values()) != set(icons):
        fail(f"icon-map {len(icon_map)} entries vs {len(icons)} icon files; "
             f"missing files {sorted(set(icon_map.values()) - set(icons))[:5]}, "
             f"unmapped files {sorted(set(icons) - set(icon_map.values()))[:5]}")
    for name in ("iconmask", "iconupon"):
        if name not in files:
            fail(f"masking asset {name} missing")
    if any(n.startswith("iconback_") for n in files):
        fail("iconback_* present; glass variant F has no background")

    try:
        from PIL import Image
        for name, fn in sorted(icons.items()):
            with Image.open(os.path.join(DRAWABLES, fn)) as im:
                if im.size != (256, 256):
                    fail(f"{fn} is {im.size}, expected 256x256")
    except ImportError:
        print("pillow not available, dimension check skipped")

    res_filter = open(os.path.join(
        ROOT, "app/src/main/res/xml/appfilter.xml"), "rb").read()
    assets_filter = open(os.path.join(
        ROOT, "app/src/main/assets/appfilter.xml"), "rb").read()
    if res_filter != assets_filter:
        fail("res/xml/appfilter.xml != assets/appfilter.xml")
    tree = ET.fromstring(res_filter)
    items = tree.findall("item")
    components = {i.get("component") for i in items}
    for pkg, drawable in icon_map.items():
        # Non-package theme assets (folder/mask/status-bar) live in the
        # drawable catalog only; real packages must be mapped.
        if ("." in pkg or pkg == "android") and pkg not in components:
            fail(f"package {pkg} has no appfilter item")
    for i in items:
        if i.get("drawable") not in files:
            fail(f"appfilter drawable {i.get('drawable')} missing")
    for tag in ("scale", "iconmask", "iconupon"):
        if tree.find(tag) is None:
            fail(f"appfilter missing <{tag}>")
    if tree.find("iconback") is not None:
        fail("appfilter has <iconback>; glass variant F = no background")
    if tree.find("scale").get("factor") != "1.05":
        fail("scale factor != 1.05 (glass variant F)")

    for path in ("app/src/main/res/xml/drawable.xml",
                 "app/src/main/assets/drawable.xml"):
        dtree = ET.parse(os.path.join(ROOT, path)).getroot()
        for i in dtree.findall("item"):
            if i.get("drawable") not in icons:
                fail(f"{path} drawable {i.get('drawable')} missing")
    icons_txt = open(os.path.join(
        ROOT, "app/src/main/assets/icons.txt"), encoding="utf-8").read()
    listed = [line.split("\t")[0] for line in icons_txt.splitlines() if line]
    if set(listed) != set(icons):
        fail(f"icons.txt {len(listed)} entries vs {len(icons)} icons")

    manifest = open(os.path.join(
        ROOT, "app/src/main/AndroidManifest.xml"), encoding="utf-8").read()
    perms = sorted(set(re.findall(r"android\.permission\.[A-Z_]+", manifest)))
    expected = ["android.permission.INTERNET",
                "android.permission.REQUEST_INSTALL_PACKAGES"]
    if perms != expected:
        fail(f"permissions {perms} != {expected}")

    print(f"audit OK: {len(icon_map)} icons, {len(items)} appfilter items, "
          f"{len(files)} drawables, permissions = in-app update only")


if __name__ == "__main__":
    main()
