#!/usr/bin/env python3
"""Generate Pinterest-ready RSS from Blogger feeds: add enclosure/media:content."""
import re, sys, urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

NODES = {
    "node1": "https://www.herohaunt.com/feeds/posts/default?alt=rss&max-results=50",
    "node2": "https://intel.herohaunt.com/feeds/posts/default?alt=rss&max-results=50",
}
NS = {"media": "http://search.yahoo.com/mrss/"}

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "HeroHauntFeed/1.0"})
    return urllib.request.urlopen(req, timeout=30).read()

def upgrade(img):
    return re.sub(r"/s\d+(-c)?/", "/s1600/", img)

def build(name, url):
    root = ET.fromstring(fetch(url))
    ch = root.find("channel")
    title = ch.findtext("title", name)
    link = ch.findtext("link", "")
    desc = ch.findtext("description", title)
    items = []
    for it in ch.findall("item"):
        thumb = it.find("media:thumbnail", NS)
        img = upgrade(thumb.get("url")) if thumb is not None else ""
        if not img:
            m = re.search(r'<img[^>]+src="([^"]+)"', it.findtext("description", ""))
            img = upgrade(m.group(1)) if m else ""
        if not img:
            continue
        t = it.findtext("title", "")
        l = it.findtext("link", "")
        d = re.sub(r"<[^>]+>", " ", it.findtext("description", ""))
        d = re.sub(r"\s+", " ", d).strip()[:500]
        pub = it.findtext("pubDate", "")
        items.append(
            f"<item><title>{escape(t)}</title><link>{escape(l)}</link>"
            f"<description>{escape(d)}</description><pubDate>{escape(pub)}</pubDate>"
            f'<enclosure url="{escape(img)}" type="image/webp"/>'
            f'<media:content url="{escape(img)}" medium="image"/></item>'
        )
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>'
           f"<title>{escape(title)}</title><link>{escape(link)}</link>"
           f"<description>{escape(desc)}</description>" + "".join(items) + "</channel></rss>")
    return xml, len(items)

if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, url in NODES.items():
        xml, n = build(name, url)
        ET.fromstring(xml)  # validate
        with open(f"{outdir}/{name}.xml", "w", encoding="utf-8") as f:
            f.write(xml)
        print(name, n, len(xml))
