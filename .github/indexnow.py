#!/usr/bin/env python3
"""IndexNow: after a deploy, report pages from the sitemap to Yandex and Bing.

Default: only pages whose <lastmod> is within the last 2 days.  --all: every page in the sitemap.
Google does not take part in IndexNow: it reads the sitemap submitted in Search Console.
"""
import json
import re
import sys
import urllib.request
from datetime import date, timedelta

HOST = "architeam.me"
KEY = "2a3b3cbe098f1dad4c56738296c1be49"
SITEMAP = "https://architeam.me/sitemap-index.xml"


def get(url):
    return urllib.request.urlopen(url, timeout=30).read().decode("utf-8")


def pages(url):
    text = get(url)
    if "<sitemapindex" in text:
        return [x for loc in re.findall(r"<loc>\s*(.*?)\s*</loc>", text) for x in pages(loc)]
    out = []
    for block in re.findall(r"<url>.*?</url>", text, re.S):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block).group(1)
        mod = re.search(r"<lastmod>(\d{4}-\d\d-\d\d)", block)
        out.append((loc, mod.group(1) if mod else ""))
    return out


since = (date.today() - timedelta(days=2)).isoformat()
urls = [u for u, mod in pages(SITEMAP) if "--all" in sys.argv or mod >= since]
if not urls:
    print("nothing new")
    sys.exit(0)
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
failed = False
for endpoint in ("https://yandex.com/indexnow", "https://api.indexnow.org/indexnow"):
    try:
        req = urllib.request.Request(endpoint, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print(endpoint, r.status, len(urls), "url(s)")
    except Exception as e:
        failed = True
        print(endpoint, "error:", e, getattr(e, "read", lambda: b"")()[:300])
sys.exit(1 if failed else 0)
