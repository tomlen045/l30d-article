#!/usr/bin/env python3
"""fix_svg_l30d.py — star-history SVG 在专用分支，单独补拉 + Chrome 转 PNG。"""
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
svg_path = os.path.join(SHOTS, "_star_history.svg")

url = "https://gcore.jsdelivr.net/gh/mvanhorn/last30days-skill@star-history-assets/star-history-light.svg"
r = subprocess.run(["curl", "-fsSL", "-o", svg_path, "--max-time", "60", url],
                   capture_output=True, text=True, timeout=90)
print("svg rc:", r.returncode, r.stderr[:80], os.path.exists(svg_path))
if not os.path.exists(svg_path):
    raise SystemExit(1)

svg = open(svg_path).read()
m = re.search(r'width="([\d.]+)[a-z]*"', svg)
h = re.search(r'height="([\d.]+)[a-z]*"', svg)
w2 = re.search(r'viewBox="[\d.\s-]+"\s+width="(\d+)', svg)
print("svg attrs:", m and m.group(1), h and h.group(1), w2 and w2.group(1), "len:", len(svg))
w = int(float(m.group(1))) if m else 1200
hh = int(float(h.group(1))) if h else 600

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cmd = ["perl", "-e", "alarm 60; exec @ARGV", CHROME, "--headless=old", "--disable-gpu",
       "--user-data-dir=/tmp/chrome_l30d", "--window-size=%d,%d" % (w, hh),
       "--screenshot=" + os.path.join(SHOTS, "star_history.png"), svg_path]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
out = os.path.join(SHOTS, "star_history.png")
print("chrome rc:", r.returncode, os.path.exists(out), os.path.getsize(out) if os.path.exists(out) else 0)
