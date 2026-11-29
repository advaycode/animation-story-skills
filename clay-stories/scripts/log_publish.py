"""Append one line to publish_log.jsonl.  Usage: python scripts/log_publish.py <slug> <posted|blocked|failed|skipped> "<note>" """
import datetime, json, sys
from common import ROOT

slug, status, note = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "")
rec = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "slug": slug, "status": status, "note": note}
with open(ROOT / "publish_log.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
today = datetime.date.today().isoformat()
posted = sum(1 for l in open(ROOT / "publish_log.jsonl", encoding="utf-8") if l.strip() and json.loads(l)["status"] == "posted" and json.loads(l)["time"][:10] == today)
print(f"logged {slug} {status}; posted today: {posted}")
