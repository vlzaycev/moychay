"""
Writes llms.txt (https://llmstxt.org): a short plain-text map of the site for AI assistants.
Titles and descriptions come from the built pages themselves, so the file never says more than the site does.
Called at the end of build.py, after sitemap.xml.
"""
import html
import os
import re

INTRO = """# Moychay Phuket

> Traditional Chinese tea house on the 2nd floor of Boat Avenue, Bang Tao (Cherngtalay), Phuket, Thailand, part of the international Moychay network. The tea master speaks English and Russian. Gong fu cha tea ceremonies, walk-in tastings of more than 200 Chinese teas, teaware and Chinese antiques. Open daily 11:00–22:00.

- Gong fu cha ceremony: 600฿ per person, about 60 minutes plus time to relax; booking on WhatsApp https://wa.me/66817959110 (Russian: Telegram https://t.me/moychay_phuket)
- Walk-in tasting: 300฿ plus tea by weight
- Online shop: https://phuket.moychay.asia/ – free delivery across Thailand from 3000฿, worldwide shipping by DHL
- The site is in English and Russian; Russian pages are under /ru/
"""


def meta(root, url, site):
    path = url[len(site):].strip("/")
    f = os.path.join(root, path, "index.html") if path else os.path.join(root, "index.html")
    if not os.path.exists(f):
        return None
    s = open(f, encoding="utf-8").read()
    t = re.search(r"<title>([^<]*)</title>", s)
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    title = html.unescape(t.group(1)).split(" | ")[0].strip() if t else path
    return title, html.unescape(d.group(1)).strip() if d else ""


def build(root, site):
    urls = re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read())
    groups = {"Main pages": [], "Tea guides and articles": [], "На русском": []}
    for u in urls:
        m = meta(root, u, site)
        if not m:
            continue
        line = f"- [{m[0]}]({u})" + (f": {m[1]}" if m[1] else "")
        if "/ru/" in u:
            groups["На русском"].append(line)
        elif "/blog/" in u and not u.endswith("/blog/"):
            groups["Tea guides and articles"].append(line)
        else:
            groups["Main pages"].append(line)
    out = INTRO + "".join(f"\n## {h}\n\n" + "\n".join(v) + "\n" for h, v in groups.items() if v)
    open(os.path.join(root, "llms.txt"), "w", encoding="utf-8").write(out)
    print("built llms.txt")
