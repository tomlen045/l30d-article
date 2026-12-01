#!/usr/bin/env python3
"""make_assets_l30d.py — 官方物料转化：ad.gif 抽帧 + star-history SVG→PNG + 引用卡。
素材零自产三层：①官方物料直搬（GIF 帧/曲线）②真实引用排版证据卡 ③无自有转化位。"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
os.makedirs(SHOTS, exist_ok=True)
SHA = "28fc8d4f40f8a9b53278e562075b78fe333ee417"
BASE = "https://gcore.jsdelivr.net/gh/mvanhorn/last30days-skill@" + SHA

# ---------- 1) 下载 ad.gif 并抽帧 ----------
gif_path = os.path.join(SHOTS, "_ad.gif")
if not os.path.exists(gif_path) or os.path.getsize(gif_path) < 9020739:
    subprocess.run(["curl", "-fsSL", "-C", "-", "-o", gif_path, "--max-time", "300",
                    BASE + "/media/pr-assets/last30days-ad.gif"], timeout=320)
    print("gif size:", os.path.getsize(gif_path) if os.path.exists(gif_path) else 0)

# ffmpeg 抽帧：开头(标题卡)、中段(报告滚动)、尾段
FF = "/opt/homebrew/bin/ffmpeg"
if not os.path.exists(FF):
    import glob
    cands = glob.glob("/opt/homebrew/Cellar/ffmpeg*/*/*/bin/ffmpeg") or glob.glob("/usr/local/bin/ffmpeg")
    FF = cands[0] if cands else "ffmpeg"
for name, ss in [("frame_open.png", "1"), ("frame_mid.png", None), ("frame_end.png", None)]:
    out = os.path.join(SHOTS, name)
    if os.path.exists(out):
        os.remove(out)
    if ss is not None:
        cmd = [FF, "-y", "-ss", ss, "-i", gif_path, "-frames:v", "1", out]
    else:
        cmd = [FF, "-y", "-i", gif_path, "-vf", "select=eq(n\\,120)", "-frames:v", "1", out]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    print(name, r.returncode, os.path.exists(out) and os.path.getsize(out))

# ---------- 2) star-history SVG → PNG（Chrome headless，视口=画布） ----------
svg_url = BASE + "/star-history-assets/star-history-light.svg"
svg_path = os.path.join(SHOTS, "_star_history.svg")
if not os.path.exists(svg_path):
    r = subprocess.run(["curl", "-fsSL", "-o", svg_path, svg_url], timeout=60)
    print("svg download rc:", r.returncode)
# 读 SVG 根元素尺寸
import re
svg = open(svg_path).read()
m = re.search(r'<svg[^>]*(?:width="(\d+)[a-z]*")[^>]*height="(\d+)[a-z]*"|viewBox="[^"]*"\s+width="(\d+)[a-z]*"\s+height="(\d+)[a-z]*"', svg)
w = h = None
if m:
    w = int(m.group(1) or m.group(3) or 0)
    h = int(m.group(2) or m.group(4) or 0)
print("svg size:", w, h)
if w and h:
    CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = ["perl", "-e", "alarm 60; exec @ARGV", CHROME, "--headless=old", "--disable-gpu",
           "--user-data-dir=/tmp/chrome_l30d",
           "--window-size=%d,%d" % (w, h),
           "--screenshot=" + os.path.join(SHOTS, "star_history.png"),
           svg_path]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    print("chrome rc:", r.returncode, os.path.exists(os.path.join(SHOTS, "star_history.png")))

print("ASSETS DONE")
