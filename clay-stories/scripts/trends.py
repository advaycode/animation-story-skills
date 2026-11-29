"""Find which story ideas are getting views right now.

Usage: python scripts/trends.py [--top 40]
Searches YouTube (via yt-dlp, no API key, nothing paid) for the queries and channels in
config/trends.json, ranks every short story video by views, and writes
ideas/trends_<date>.json plus ideas/trends_latest.md (a readable ranked list).

Views are the signal. Revenue is not public for anyone's videos, so "what makes money" is
approximated by "what gets watched". Titles in this genre summarise the whole plot
("X does Y, But Z"), so the title is the idea.
Use the results for THEMES only: never reuse a source's characters, names, lines or footage.
"""
import datetime, json, re, subprocess, sys
from pathlib import Path
from common import ROOT

FMT = "%(id)s\t%(view_count)s\t%(duration)s\t%(channel)s\t%(title)s"


def fetch(target):
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "--ignore-errors", "--no-warnings", "--print", FMT, target],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    rows = []
    for line in r.stdout.splitlines():
        p = line.split("\t")
        if len(p) < 5:
            continue
        try:
            views = int(float(p[1]))
        except ValueError:
            continue
        dur = None if p[2] in ("NA", "None", "") else float(p[2])
        rows.append({"id": p[0], "views": views, "duration": dur, "channel": p[3], "title": p[4].strip()})
    return rows


def main():
    cfg = json.loads((ROOT / "config" / "trends.json").read_text(encoding="utf-8"))
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 40
    seen, rows = set(), []
    for q in cfg["queries"]:
        for r in fetch(f"ytsearch{cfg.get('per_query', 30)}:{q}"):
            r["source"] = f"search: {q}"
            rows.append(r)
    for ch in cfg["channels"]:
        for r in fetch(f"https://www.youtube.com/{ch}/shorts")[: cfg.get("per_channel", 60)]:
            r["source"] = f"channel: {ch}"
            rows.append(r)
    keep = []
    story = re.compile("|".join(cfg["must_match"]), re.I)
    junk = re.compile("|".join(cfg.get("exclude", ["$^"])), re.I)
    for r in sorted(rows, key=lambda x: -x["views"]):
        if r["id"] in seen or (r["duration"] and r["duration"] > cfg.get("max_seconds", 200)):
            continue
        if not story.search(r["title"]) or junk.search(r["title"]) or len(r["title"].split()) < 5:
            continue
        seen.add(r["id"])
        keep.append(r)
    keep = keep[:top]
    day = datetime.date.today().isoformat()
    out = ROOT / "ideas"
    out.mkdir(exist_ok=True)
    (out / f"trends_{day}.json").write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    md = [f"# Trending story ideas, {day}", "", f"{len(rows)} videos scanned, {len(keep)} kept. Ranked by views.", "",
          "| # | Views | Title | Channel |", "|---|---|---|---|"]
    md += [f"| {i} | {r['views']:,} | {r['title'].replace('|', '/')} | {r['channel']} |" for i, r in enumerate(keep, 1)]
    (out / "trends_latest.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"OK: scanned {len(rows)}, kept {len(keep)} -> {out / 'trends_latest.md'}")
    for r in keep[:10]:
        print(f"  {r['views']:>12,}  {r['title'][:90]}")


if __name__ == "__main__":
    main()
