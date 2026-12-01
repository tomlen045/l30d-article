#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""publish_l30d.py — l30d-article 双仓发布（GitHub + Gitee），返回新 SHA 用于重锚。"""
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "l30d-article"
GH_USER, GE_USER = "tomlen045", "tomlen"

TOK = open(os.path.expanduser("~/.hermes/cache/scratch/.gh_token")).read().strip()
ge_tok = open(os.path.expanduser("~/.hermes/cache/scratch/gitee_tokens.txt")).read().strip().splitlines()[0].strip()


def run(cmd):
    e = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, shell=True, env=e, timeout=300)
    return r.returncode, (r.stdout + r.stderr).strip()


if not os.path.exists(os.path.join(HERE, ".git")):
    run("git init -b main && git add -A && git -c user.name=hermes -c user.email=hermes@local commit -m 'last30days trending article: assets + html'")
rc, out = run("git add -A && git -c user.name=hermes -c user.email=hermes@local commit -m 'assets' --allow-empty || true")
rc, out = run("git rev-parse HEAD")
print("LOCAL HEAD:", out)

# GitHub
req = urllib.request.Request("https://api.github.com/repos/%s/%s" % (GH_USER, REPO),
    headers={"User-Agent": "curl/8.0", "Authorization": "Bearer " + TOK})
try:
    urllib.request.urlopen(req, timeout=25)
    print("GH repo exists")
except urllib.error.HTTPError as e:
    if e.code == 404:
        body = json.dumps({"name": REPO, "private": False,
            "description": "last30days-skill trending article assets (CN wechat)"}).encode()
        req2 = urllib.request.Request("https://api.github.com/user/repos", data=body, method="POST",
            headers={"User-Agent": "curl/8.0", "Authorization": "Bearer " + TOK,
                     "Content-Type": "application/json"})
        urllib.request.urlopen(req2, timeout=30)
        print("GH repo created")
    else:
        raise
run("git remote remove gh 2>/dev/null")
run("git remote add gh https://%s:%s@github.com/%s/%s.git" % (GH_USER, TOK, GH_USER, REPO))
rc, out = run("git push -u gh main")
print("GH PUSH:", rc, out[-160:])
if rc != 0:
    sys.exit(1)

# Gitee
qt = urllib.parse.quote(ge_tok)
try:
    r = urllib.request.urlopen("https://gitee.com/api/v5/repos/%s/%s?access_token=%s" % (GE_USER, REPO, qt), timeout=25)
    print("GE repo exists")
except urllib.error.HTTPError:
    data = urllib.parse.urlencode({"access_token": ge_tok, "name": REPO,
        "description": "last30days trending article assets", "private": "false",
        "auto_init": "false"}).encode()
    r = urllib.request.urlopen(urllib.request.Request("https://gitee.com/api/v5/user/repos", data=data, method="POST"), timeout=30)
    print("GE created:", json.loads(r.read())["full_name"])
run("git remote remove origin 2>/dev/null")
run("git remote add origin https://%s:%s@gitee.com/%s/%s.git" % (GE_USER, ge_tok, GE_USER, REPO))
rc, out = run("git push -u origin main")
print("GE PUSH:", rc, out[-160:])
if rc != 0:
    sys.exit(2)
data = urllib.parse.urlencode({"access_token": ge_tok, "name": REPO, "private": "false"}).encode()
urllib.request.urlopen(urllib.request.Request("https://gitee.com/api/v5/repos/%s/%s" % (GE_USER, REPO), data=data, method="PATCH"), timeout=30)
print("GE public OK")

for probe in ["https://github.com/%s/%s" % (GH_USER, REPO),
              "https://gitee.com/%s/%s" % (GE_USER, REPO)]:
    try:
        print("READBACK", urllib.request.urlopen(probe, timeout=25).getcode(), probe)
    except Exception as ex:
        print("READBACK FAIL", str(ex)[:50], probe)
print("DONE")
