#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_cards_l30d.py — 引用证据卡×2 + 封面 900x383。定版配色：深色+金。/usr/bin/python3 运行。"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
W = 1400
BG = (40, 44, 52)
GOLD = (240, 180, 65)
FG = (171, 178, 191)
WHITE = (240, 244, 248)
GREY = (139, 148, 158)
MONO = "/System/Library/Fonts/Menlo.ttc"
CJK = "/System/Library/Fonts/STHeiti Medium.ttc"


def cfont(sz):
    return ImageFont.truetype(CJK, sz)


def mfont(sz):
    return ImageFont.truetype(MONO, sz)


def has_cjk(s):
    return any('\u4e00' <= ch <= '\u9fff' for ch in s)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=f) > maxw:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def card(fn, tag, lines_specs, h):
    img = Image.new("RGB", (W, h), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, W, h), 14, fill=BG, outline=(60, 64, 72), width=2)
    d.rectangle((0, 0, 10, h), fill=GOLD)
    y = 40
    d.text((44, y), tag, font=cfont(17), fill=GOLD)
    y += 44
    for text, sz, color, fkind in lines_specs:
        f = (mfont if fkind == "m" else cfont)(sz)
        for ln in wrap(d, text, f, W - 88):
            d.text((44, y), ln, font=f, fill=color)
            y += int(sz * 1.75)
        y += 10
    img.save(os.path.join(SHOTS, fn))
    print("saved", fn)


# 卡1：定位金句（README 原句 + 翻译）
card("card_positioning.png", "官方 README 原句 · 定位",
     [("\"Google aggregates editors. /last30days searches people.\"", 24, WHITE, "m"),
      ("Google 聚合的是编辑写的东西，/last30days 搜的是「人」本身。", 24, FG, "c"),
      ("Reddit 的顶帖、X 的热评、YouTube 的转录、Polymarket 的真金白银赔率——", 21, GREY, "c"),
      ("每个平台都是孤岛，钥匙在你自己手里，代理替你同时潜入全部。", 21, GREY, "c")],
     h=360)

# 卡2：用户证言（真实推文，README What people are saying）
card("card_quote.png", "网友证言 · @itsjasonai",
     [("\"I've been manually searching Reddit and X for research", 22, WHITE, "m"),
      ("before every piece of content I write. Tab by tab.", 22, WHITE, "m"),
      ("That's the part that takes 90 minutes. This eliminates it.\"", 22, WHITE, "m"),
      ("（以前写每篇内容前，我都要一个个标签页手动搜 Reddit 和 X——", 21, FG, "c"),
      ("这 90 分钟，被它干掉了。）", 21, FG, "c")],
     h=360)

# ---------- 封面 ----------
CW, CH = 900, 383
CBG = (11, 14, 26)
img = Image.new("RGB", (CW, CH), CBG)
d = ImageDraw.Draw(img)
for x in range(0, CW, 60):
    d.line((x, 0, x, CH), fill=(20, 24, 38))
for y in range(0, CH, 60):
    d.line((0, y, CW, y), fill=(20, 24, 38))
d.rectangle((0, 0, 10, CH), fill=GOLD)

d.text((36, 32), "热点快跟 · GitHub 当日 Trending 榜首", font=cfont(16), fill=GOLD)
d.text((36, 72), "Google 还在搜编辑，", font=cfont(42), fill=WHITE)
d.text((36, 132), "它已经搜遍了 30 个平台的人", font=cfont(42), fill=WHITE)
d.text((36, 212), "last30days：Reddit / X / 油管 / TikTok 一锅端，AI 陪审团出简报",
       font=cfont(19), fill=GREY)

d.rectangle((610, 230, 864, 352), fill=(17, 21, 34), outline=(42, 48, 66))
d.text((626, 242), "11 个月增速", font=cfont(15), fill=GOLD)
d.text((626, 270), "7.7万+ 星", font=cfont(30), fill=(63, 185, 80))
d.text((626, 314), "近 30 天 +11,560", font=cfont(15), fill=(248, 81, 73))
d.text((626, 334), "MIT 开源 · 榜首当日仍在更新", font=cfont(12), fill=GREY)

d.rectangle((36, 328, 500, 358), fill=(5, 6, 12))
d.text((46, 333), "一次调研 90 分钟 → 一条命令", font=cfont(17), fill=WHITE)

out = os.path.join(HERE, "l30d_cover.png")
img.save(out)
print("saved cover")
