#!/usr/bin/env python3
"""
Tells Bing, Yandex and other IndexNow engines which pages changed. Not part of the build: run it
after a push has been deployed (GitHub Pages), so the engines fetch the new version.

    python3 _build/indexnow.py --since <git-ref>   # pages whose sitemap <lastmod> changed since that commit
    python3 _build/indexnow.py URL [URL ...]       # specific pages
    add --dry-run to only print the list

The key is public by design (https://www.indexnow.org/documentation): the file KEY.txt in the site root proves
we own the domain. It is not a secret.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

KEY = "b50ec5f7ccba95fe6100ecef56e77d26"
HOST = "teaphuket.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lastmods(xml):
    return dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml))


def changed_since(ref):
    old = subprocess.run(["git", "show", f"{ref}:sitemap.xml"], cwd=ROOT, capture_output=True, text=True).stdout
    new = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    a, b = lastmods(old), lastmods(new)
    return [u for u, d in b.items() if a.get(u) != d]


def submit(urls):
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if args[:1] == ["--since"]:
        urls = changed_since(args[1])
    else:
        urls = args
    urls = [u for u in urls if u.startswith(f"https://{HOST}/")]
    print("\n".join(urls) or "nothing to submit")
    if urls and not dry:
        print("IndexNow:", submit(urls), f"({len(urls)} URLs)")
