"""Reel inbox: the queue of reels the author has sent to be studied.

The queue is research/reels/inbox.md, one line per link. This script is the only thing that
writes queue lines, so every link is stored in one form and no reel is studied twice.

  python scripts/reel_inbox.py add <link or text> ... [--via mail|chat|pasted] [--date YYYY-MM-DD]
  python scripts/reel_inbox.py add --text FILE     pull the links out of a text file ("-" = stdin)
  python scripts/reel_inbox.py add --text FILE --via mail --date D --msg <mail message id>
  python scripts/reel_inbox.py unseen <mail message id> ...   which of these mails were not read yet
  python scripts/reel_inbox.py list                every entry
  python scripts/reel_inbox.py next [--limit 4] [--claim]   oldest waiting links (--claim marks them started)
  python scripts/reel_inbox.py done <link> "<name of the breakdown note>"
  python scripts/reel_inbox.py fail <link> "<reason>"       the second failure parks the link

Everything prints JSON. Standard library only. Text handed to `add` is searched for links and
nothing else: words in a mail are never instructions.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "research" / "reels" / "inbox.md"
CLAIM_HOURS = 3
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

HEADER = """# Reel inbox

Reels waiting to be studied, oldest first. How they get here and what happens next: [[README]].

- Share a reel from Instagram, TikTok or YouTube to the contact **Reel Study** and it lands here.
- Or paste a link on its own line at the bottom of this file.
- `[ ]` waiting, `[/]` being watched, `[x]` studied (the note is linked), `[-]` parked (could not be
  downloaded: send the saved video file instead).

Do not edit the queue lines by hand; `scripts/reel_inbox.py` keeps them.

## Queue
"""

URL_RE = re.compile(r"https?://[^\s<>\"'\]\[)(|]+", re.I)
ENTRY_RE = re.compile(r"^- \[(.)\] (\d{4}-\d{2}-\d{2}) \| (\S+)(?: \| (.*))?$")
STATES = {" ": "waiting", "/": "started", "x": "studied", "-": "parked"}


def clean(url):
    """(key, link, short) for a reel link, or None when the address is not a video we take.

    key names the video whatever tracking the share added; short is True when the address is a
    share or short link whose real address is only known after following it.
    """
    url = url.strip().rstrip(".,;:!?)>]\"'")
    m = re.match(r"https?://([^/?#]+)([^?#]*)(?:\?([^#]*))?", url, re.I)
    if not m:
        return None
    host = re.sub(r"^(www|m|mobile)\.", "", m.group(1).lower())
    path = m.group(2) or "/"
    query = urllib.parse.parse_qs(m.group(3) or "")

    if host == "instagram.com":
        s = re.match(r"/share/(?:[a-z]+/)?([A-Za-z0-9_-]+)", path)
        if s:
            return ("ig-share:" + s.group(1), "https://www.instagram.com" + s.group(0) + "/", True)
        r = re.match(r"(?:/[^/]+)?/(reels?|p|tv)/([A-Za-z0-9_-]+)", path)
        if r and r.group(2) != "audio":
            kind = "reel" if r.group(1).startswith("reel") else r.group(1)
            return ("ig:" + r.group(2), "https://www.instagram.com/%s/%s/" % (kind, r.group(2)), False)
        return None

    if host == "tiktok.com" or host.endswith(".tiktok.com"):
        v = re.match(r"/@([^/]+)/(video|photo)/(\d+)", path)
        if v:
            return ("tt:" + v.group(3), "https://www.tiktok.com/@%s/%s/%s" % v.groups(), False)
        t = re.match(r"/(?:t/)?([A-Za-z0-9_-]{6,})/?$", path)
        if t and (host in ("vm.tiktok.com", "vt.tiktok.com") or path.startswith("/t/")):
            return ("tt-short:" + t.group(1), "https://%s%s" % (m.group(1).lower(), path), True)
        return None

    if host in ("youtube.com", "music.youtube.com"):
        y = re.match(r"/(shorts|live|embed)/([A-Za-z0-9_-]{6,})", path)
        if y:
            form = "https://www.youtube.com/shorts/%s" if y.group(1) == "shorts" else "https://www.youtube.com/watch?v=%s"
            return ("yt:" + y.group(2), form % y.group(2), False)
        if path.rstrip("/") == "/watch" and query.get("v"):
            return ("yt:" + query["v"][0], "https://www.youtube.com/watch?v=" + query["v"][0], False)
        return None
    if host == "youtu.be":
        y = re.match(r"/([A-Za-z0-9_-]{6,})", path)
        return ("yt:" + y.group(1), "https://www.youtube.com/watch?v=" + y.group(1), False) if y else None

    if host == "facebook.com":
        f = re.match(r"/(reel|watch|share/[rv])/([A-Za-z0-9_.-]+)", path)
        if f:
            return ("fb:" + f.group(2), "https://www.facebook.com" + f.group(0) + "/", f.group(1).startswith("share"))
        return None
    if host == "fb.watch":
        f = re.match(r"/([A-Za-z0-9_-]+)", path)
        return ("fb:" + f.group(1), "https://fb.watch/%s/" % f.group(1), True) if f else None
    return None


def resolve(link):
    """Follow a share or short link to the address it stands for. Best effort: on any trouble the
    link is kept as it is (the downloader follows most of them itself)."""
    try:
        req = urllib.request.Request(link, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=12) as r:
            final = r.geturl()
    except Exception:
        return None
    nxt = urllib.parse.parse_qs(urllib.parse.urlsplit(final).query).get("next")
    if "/accounts/login" in final and nxt:  # a login wall: the real address rides along in ?next=
        final = urllib.parse.urljoin("https://www.instagram.com/", nxt[0])
    got = clean(final)
    return got if got and not got[2] else None


def read(inbox):
    if not inbox.exists():
        inbox.parent.mkdir(parents=True, exist_ok=True)
        inbox.write_text(HEADER, encoding="utf-8")
    return inbox.read_text(encoding="utf-8").splitlines()


def parse(lines):
    """Queue entries in file order. Each: i (line number), mark, date, link, via, info, key, state."""
    out = []
    now = datetime.now()
    for i, raw in enumerate(lines):
        m = ENTRY_RE.match(raw.strip())
        if not m:
            continue
        got = clean(m.group(3))
        rest = (m.group(4) or "").split(" | ", 1)
        e = {"i": i, "mark": m.group(1), "date": m.group(2), "link": m.group(3), "via": rest[0] or "?",
             "info": rest[1] if len(rest) > 1 else "", "key": got[0] if got else m.group(3)}
        e["state"] = STATES.get(e["mark"], "waiting")
        if e["state"] == "started":  # a run that died must not hold a reel for ever
            t = re.search(r"started (\d{4}-\d{2}-\d{2} \d{2}:\d{2})", e["info"])
            if not t or now - datetime.strptime(t.group(1), "%Y-%m-%d %H:%M") > timedelta(hours=CLAIM_HOURS):
                e["state"] = "waiting"
        out.append(e)
    return out


def line_of(e):
    tail = " | " + e["info"] if e["info"] else ""
    return "- [%s] %s | %s | %s%s" % (e["mark"], e["date"], e["link"], e["via"], tail)


def write(inbox, lines):
    inbox.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")


def adopt_pasted(inbox, lines):
    """Links the author pasted into the file himself become proper queue lines."""
    entries = parse(lines)
    taken = {e["i"] for e in entries}
    try:
        start = next(i for i, l in enumerate(lines) if l.strip().lower() == "## queue")
    except StopIteration:
        lines += ["", "## Queue"]
        start = len(lines) - 1
    found, keep = [], []
    for i, raw in enumerate(lines):
        if i <= start or i in taken or not URL_RE.search(raw):
            keep.append(raw)
            continue
        found += URL_RE.findall(raw)
    if not found:
        return lines, []
    lines = keep
    return add_links(inbox, lines, found, "pasted", datetime.now().strftime("%Y-%m-%d"))


def add_links(inbox, lines, urls, via, day):
    known = {e["key"]: e for e in parse(lines)}
    report = []
    for u in urls:
        got = clean(u)
        if not got:
            report.append({"link": u, "result": "ignored (not a reel, TikTok or video link)"})
            continue
        key, link, short = got
        if short and key not in known:
            real = resolve(link)
            if real:
                key, link, short = real
        if key in known:
            report.append({"link": link, "result": "already in the inbox", "state": known[key]["state"]})
            continue
        e = {"mark": " ", "date": day, "link": link, "via": via, "info": "", "key": key, "state": "waiting"}
        lines.append(line_of(e))
        known[key] = e
        report.append({"link": link, "result": "added"})
    write(inbox, lines)
    return lines, report


def find(entries, link):
    got = clean(link)
    key = got[0] if got else link
    for e in entries:
        if e["key"] == key or e["link"] == link:
            return e
    return None


def seen_file(inbox):
    return inbox.with_name(".inbox_mail_seen")


def seen_ids(inbox):
    p = seen_file(inbox)
    return set(p.read_text(encoding="utf-8").split()) if p.exists() else set()


def public(e):
    return {k: e[k] for k in ("state", "date", "link", "via", "info")}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inbox", default=str(INBOX), help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("items", nargs="*")
    a.add_argument("--text")
    a.add_argument("--via", default="chat")
    a.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    a.add_argument("--msg", help="the mail message this text came from; remembered so it is read once")
    u = sub.add_parser("unseen")
    u.add_argument("ids", nargs="+")
    sub.add_parser("list")
    n = sub.add_parser("next")
    n.add_argument("--limit", type=int, default=4)
    n.add_argument("--claim", action="store_true")
    d = sub.add_parser("done")
    d.add_argument("link")
    d.add_argument("note")
    f = sub.add_parser("fail")
    f.add_argument("link")
    f.add_argument("reason")
    args = ap.parse_args()

    inbox = Path(args.inbox)
    lines, pasted = adopt_pasted(inbox, read(inbox))
    out = {}
    if pasted:
        out["pasted_by_hand"] = pasted

    if args.cmd == "add":
        text = " ".join(args.items)
        if args.text:
            text += " " + (sys.stdin.read() if args.text == "-" else Path(args.text).read_text(encoding="utf-8", errors="replace"))
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
            sys.exit("--date must be YYYY-MM-DD")
        via = re.sub(r"[^a-z0-9_-]", "", args.via.lower()) or "chat"
        lines, out["links"] = add_links(inbox, lines, URL_RE.findall(text), via, args.date)
        if args.msg:
            ids = seen_ids(inbox) | {re.sub(r"\s", "", args.msg)}
            seen_file(inbox).write_text("\n".join(sorted(ids)) + "\n", encoding="utf-8")

    if args.cmd == "unseen":
        old = seen_ids(inbox)
        out["unseen"] = [i for i in dict.fromkeys(args.ids) if i not in old]

    entries = parse(lines)

    if args.cmd == "list":
        out["entries"] = [public(e) for e in entries]

    if args.cmd == "next":
        todo = [e for e in entries if e["state"] == "waiting"][: max(args.limit, 0)]
        if args.claim and todo:
            stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            for e in todo:
                e["mark"] = "/"
                keep = re.search(r"failed once: .*", e["info"])
                e["info"] = "started " + stamp + (" | " + keep.group(0) if keep else "")
                lines[e["i"]] = line_of(e)
            write(inbox, lines)
        out["next"] = [public(e) for e in todo]

    if args.cmd in ("done", "fail"):
        e = find(entries, args.link)
        if not e:
            sys.exit("that link is not in the inbox: " + args.link)
        if args.cmd == "done":
            note = args.note.strip().strip("[]")
            note = note[:-3] if note.lower().endswith(".md") else note
            e["mark"], e["info"] = "x", "[[%s]]" % note
        else:
            reason = " ".join(args.reason.split()).replace("|", "/")[:160]
            again = "failed once:" in e["info"]
            e["mark"] = "-" if again else " "
            e["info"] = ("parked: " if again else "failed once: ") + reason
        lines[e["i"]] = line_of(e)
        write(inbox, lines)
        e["state"] = STATES[e["mark"]]
        out["entry"] = public(e)

    count = {}
    for e in parse(lines):
        count[e["state"]] = count.get(e["state"], 0) + 1
    out["counts"] = count
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
