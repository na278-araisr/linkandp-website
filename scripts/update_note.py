"""noteのRSSから新着記事を読み取り、note.json に書き出す（GitHub Actionsで毎日実行）。"""
import json, re, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

RSS = "https://note.com/major_bee4387/rss"
MEDIA = "{http://search.yahoo.com/mrss/}"

req = urllib.request.Request(RSS, headers={"User-Agent": "linkandp-website-note-sync"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
items = []
for it in root.iter("item"):
    title = (it.findtext("title") or "").strip()
    link = (it.findtext("link") or "").strip()
    if not title or not link.startswith("https://note.com/"):
        continue
    try:
        date = parsedate_to_datetime(it.findtext("pubDate")).strftime("%Y-%m-%d")
    except Exception:
        date = ""
    th = it.find(MEDIA + "thumbnail")
    thumb = ((th.text or th.get("url") or "") if th is not None else "").strip()
    if not thumb.startswith("https://"):
        thumb = ""
    desc = re.sub(r"<[^>]+>", "", it.findtext("description") or "")
    m = re.match(r"\s*(「[^」]{1,120}」)", desc)
    lead = m.group(1) if m else desc.strip()[:60]
    items.append({"title": title, "link": link, "date": date, "thumb": thumb, "lead": lead})

if items:
    with open("note.json", "w", encoding="utf-8") as f:
        json.dump(items[:10], f, ensure_ascii=False, indent=0)
        f.write("\n")
    print(f"{len(items[:10])} items")
