#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qa_l30d.py — 热点文自检四件套：标签配对/微信存活规则/敏感信息/事实核对。"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "l30d_article.html")
SHA = "28fc8d4f40f8a9b53278e562075b78fe333ee417"

html = open(TARGET, encoding="utf-8").read()
issues = []

# 1) 标签配对
stack = []
VOID = {"img", "br", "hr", "meta", "link", "input"}
for m in re.finditer(r"<(/?)([a-zA-Z0-9]+)[^>]*?(/?)>", html):
    close, tag, selfclose = m.group(1), m.group(2).lower(), m.group(3)
    if tag in VOID or selfclose:
        continue
    if not close:
        stack.append((tag, m.start()))
    else:
        if not stack:
            issues.append("L%d 多余闭合 </%s>" % (html[:m.start()].count("\n") + 1, tag))
        elif stack[-1][0] != tag:
            issues.append("L%d 标签交叉: 期待 </%s> 实得 </%s>"
                          % (html[:m.start()].count("\n") + 1, stack[-1][0], tag))
            while stack and stack[-1][0] != tag:
                stack.pop()
            if stack:
                stack.pop()
        else:
            stack.pop()
for tag, pos in stack:
    issues.append("未闭合 <%s> @%d" % (tag, pos))

# 2) 双分号
for m in re.finditer(r";;", html):
    issues.append("双分号 @%d" % m.start())

# 3) 87% 宽 + 显式对齐
n_sec = 0
for m in re.finditer(r"<(section|img)[^>]*>", html):
    t = m.group(0)
    if m.group(1) == "section":
        n_sec += 1
        if "width:87%" not in t:
            issues.append("section 宽度非87%% @%d" % m.start())
        if "text-align" not in t:
            issues.append("section 缺显式对齐 @%d" % m.start())
    else:
        if "width:87%" not in t:
            issues.append("img 宽度非87%% @%d" % m.start())
for m in re.finditer(r"<p[^>]*>", html):
    if "text-align" not in m.group(0):
        issues.append("p 缺显式对齐 @%d" % m.start())

# 4) 敏感信息
SENS = [r"172\.16\.", r"172\.18\.", r"10\.92[\.\s]",
        r"ghp_[A-Za-z0-9]{20,}", r"[0-9a-f]{32}"]
for m in re.finditer("|".join("(%s)" % p for p in SENS), html):
    ctx = html[max(0, m.start() - 140):m.start()]
    if "jsdelivr.net/gh/" in ctx and re.fullmatch(r"[0-9a-f]{32,40}", m.group(0)):
        continue
    issues.append("敏感命中: %s @%d" % (m.group(0)[:24], m.start()))

# 5) CDN 锚定：SHA 一致 + gcore 域
anchors = re.findall(r"https://[^\"']+jsdelivr\.net/gh/[^\"']+", html)
for a in anchors:
    if "@" + SHA not in a:
        issues.append("CDN 锚非 @%s: %s" % (SHA[:7], a[:70]))
    if not a.startswith("https://gcore.jsdelivr.net"):
        issues.append("CDN 域非 gcore: %s" % a[:70])

# 6) 事实口径（API 核定值）
FACTS = ["78,000+ 星", "MIT", "mvanhorn/last30days-skill", "11 个月", "77.7K",
         "+11,560", "npx skills add mvanhorn/last30days-skill -g",
         "/plugin marketplace add mvanhorn/last30days-skill",
         "xiaohongshu", "juejin", "v2ex", "~/Documents/Last30Days/"]
for f in FACTS:
    if f not in html and f.upper() not in html.upper():
        issues.append("缺事实要素: %s" % f)
# 禁假精确：正文不得出现六位精确星数
if re.search(r"78\d{3}星|78\d{3} 星", html.replace("78,000+ 星", "")):
    issues.append("疑似假精确星数")
# X 七天纵深必须披露（防止读者误解 30 天全纵深）
if "只搜得到最近一周" not in html:
    issues.append("缺 X 7 天纵深披露")

# 7) 素材一致性：正文引用的 shots 图必须存在
for a in anchors:
    fn = a.rsplit("/", 1)[-1]
    if not os.path.exists(os.path.join(HERE, "shots", fn)):
        issues.append("缺本地素材: %s" % fn)

print("sections=%d imgs=%d cdn=%d" % (n_sec, len(anchors), len(anchors)))
if issues:
    print("TOTAL ISSUES:", len(issues))
    for i in issues[:40]:
        print(" -", i)
    sys.exit(1)
print("TOTAL ISSUES: 0")
