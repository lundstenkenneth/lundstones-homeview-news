import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

p = Path("news.json")
try:
    data = json.loads(p.read_text())
except Exception:
    data = {}
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent":"LundstonesHomeview/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()
sources = {
    "police": "https://api.politiloggen.politiet.no/messagethreads?take=100&skip=0&sortByEnum=LastMessageOn&timeSpanType=LastQuarter",
    "vg": "https://www.vg.no/rss/feed/",
    "guardian": "https://www.theguardian.com/world/rss",
}
status = {}
for name, url in sources.items():
    try:
        raw = get(url)
        if name == "police":
            data[name] = json.loads(raw)
        else:
            root = ET.fromstring(raw)
            data[name] = [{"title": i.findtext("title"), "link": i.findtext("link"), "pubDate": i.findtext("pubDate")} for i in root.findall(".//item")[:20]]
        status[name] = {"ok": True, "updated": datetime.now(timezone.utc).isoformat()}
    except Exception as e:
        status[name] = {"ok": False, "error": str(e), "updated": data.get("status", {}).get(name, {}).get("updated")}
data["status"] = status
p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
if not any(s["ok"] for s in status.values()):
    print("All sources failed; see news.json")
