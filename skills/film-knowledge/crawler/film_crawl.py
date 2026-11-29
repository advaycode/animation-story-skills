#!/usr/bin/env python3
"""
film_crawl.py: builds the filmmaking knowledge corpus for mograph/knowledge.

Pattern taken from HolyClaude/agents/crawler_agent.py (polite rate limiter, retry with
backoff, sha256 catalog, validation gate) and from ~/tools/yt-research (yt-dlp search),
re-pointed at film craft. Six sources, each resumable (a page already on disk is skipped):

  wikipedia   MediaWiki API plain-text extracts for the seed titles in sources.json, every
              spine term (top search hit), and one hop of links out of the glossary pages.
  wikibooks   Every page under the given prefixes (Movie Making Manual etc.).
  gutenberg   gutendex.com search -> plain-text books (public domain).
  archive     archive.org advancedsearch -> djvu full text where a text file exists.
  web         Curated URLs (sources.json "web_urls"), main-text extraction with bs4.
  youtube     yt-dlp searches (sources.json "youtube_queries") -> English subtitles as a
              timestamped transcript. No video or audio is downloaded.

Usage
  python film_crawl.py all                     # everything, resumable
  python film_crawl.py wikipedia web           # chosen sources
  python film_crawl.py index                   # rebuild catalog.json + index_by_topic.json only
  python film_crawl.py --max 20 wikipedia      # cap per source (smoke test)

Output (knowledge/corpus/)
  <source>/<uid>.md          one file per document: YAML-ish header + text
  catalog.json               every document: uid, source, url, title, license, chars, topics
  index_by_topic.json        spine term -> [uid, ...] ranked by how often the term appears
  crawl.log                  what happened

Licensing is recorded per document ("cc" = may be quoted; "ref" = read for understanding,
paraphrase only). Nothing here is ever copied into a film.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.robotparser
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

HERE = Path(__file__).resolve().parent
KNOW = HERE.parent
CORPUS = KNOW / "corpus"
SOURCES = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
SPINE = KNOW / "00_SPINE.md"

UA = "mograph-film-knowledge-crawler/1.0 (personal research library; polite; respects robots.txt)"
POLITE_DELAY = {"default": 1.0, "en.wikipedia.org": 8.0, "en.wikibooks.org": 8.0,  # Wikimedia 429s above ~500 req/h for anonymous clients (2026-11-27)
                "gutendex.com": 0.5, "www.gutenberg.org": 1.0, "archive.org": 1.0,
                "raw.githubusercontent.com": 0.3, "tvtropes.org": 2.5, "www.studiobinder.com": 1.5}
MAX_RETRIES = 3
BACKOFF_BASE = 1.6
MIN_CHARS = 600

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA, "Accept-Language": "en"})

LOG = open(CORPUS / "crawl.log", "a", encoding="utf-8") if CORPUS.exists() else None


def log(msg: str) -> None:
    line = f"{datetime.now().strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    if LOG:
        LOG.write(line + "\n")
        LOG.flush()


# ── rate limiter + robots ─────────────────────────────────────────────────────

class RateLimiter:
    def __init__(self) -> None:
        self._last: dict[str, float] = defaultdict(float)

    def wait(self, domain: str) -> None:
        delay = POLITE_DELAY.get(domain, POLITE_DELAY["default"])
        elapsed = time.monotonic() - self._last[domain]
        if elapsed < delay:
            time.sleep(delay - elapsed)
        self._last[domain] = time.monotonic()


_rate = RateLimiter()
_robots: dict[str, Optional[urllib.robotparser.RobotFileParser]] = {}


def allowed(url: str) -> bool:
    p = urllib.parse.urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = SESSION.get(base + "/robots.txt", timeout=10)
            if r.status_code == 200:
                rp.parse(r.text.splitlines())
                _robots[base] = rp
            else:
                _robots[base] = None
        except requests.RequestException:
            _robots[base] = None
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(UA, url)


def fetch(url: str, *, params: Optional[dict] = None, timeout: int = 25,
          check_robots: bool = True) -> Optional[requests.Response]:
    domain = urllib.parse.urlparse(url).netloc
    if url.endswith("/w/api.php"):
        # Wikimedia's robots.txt disallows /w/ for page crawlers, but the action API is the
        # sanctioned programmatic interface (mediawiki.org/wiki/API:Etiquette): descriptive
        # User-Agent, serial requests, maxlag. We do all three, so the robots gate is not applied.
        check_robots = False
        if params is not None:
            params = {**params, "maxlag": 5}
    if check_robots and not allowed(url):
        log(f"  robots.txt disallows {url}")
        return None
    attempt, throttled = 0, 0
    while attempt < MAX_RETRIES:
        _rate.wait(domain)
        try:
            r = SESSION.get(url, params=params, timeout=timeout)
            if r.status_code == 429:
                # a rate limit is not a failure of this request: wait it out (longer each time),
                # up to about 20 minutes in all, without spending a retry
                throttled += 1
                if throttled > 6:
                    return None
                wait = int(r.headers.get("Retry-After", 0)) or min(90 * throttled, 600)
                log(f"  429 from {domain}; waiting {wait}s")
                time.sleep(wait)
                continue
            if r.status_code in (403, 404, 410):
                return None
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == MAX_RETRIES - 1:
                return None
            time.sleep(BACKOFF_BASE ** attempt)
        attempt += 1
    return None


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def uid_for(url: str) -> str:
    return sha(url)[:16]


# ── document ──────────────────────────────────────────────────────────────────

@dataclass
class Doc:
    uid: str
    source: str
    url: str
    title: str
    license: str          # cc | ref
    text: str
    tag: str = ""
    meta: dict = field(default_factory=dict)
    fetched_at: str = ""

    def path(self) -> Path:
        return CORPUS / self.source / f"{self.uid}.md"

    def save(self) -> bool:
        text = clean_text(self.text)
        if len(text) < MIN_CHARS:
            return False
        if self.source != "web" and not looks_english(text):
            # curated web URLs are kept whatever their language (the Wan system prompts are
            # mostly Chinese with the English prompts inside); the English gate is for the
            # discovered sources only
            return False
        self.fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.path().parent.mkdir(parents=True, exist_ok=True)
        head = {
            "uid": self.uid, "source": self.source, "url": self.url, "title": self.title,
            "license": self.license, "tag": self.tag, "fetched_at": self.fetched_at,
            "chars": len(text), **{f"meta_{k}": v for k, v in self.meta.items()},
        }
        lines = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in head.items()] + ["---", ""]
        self.path().write_text("\n".join(lines) + text + "\n", encoding="utf-8")
        return True


def clean_text(t: str) -> str:
    t = t.replace("\r\n", "\n").replace("\xa0", " ")
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def looks_english(t: str) -> bool:
    sample = t[:4000]
    ascii_ratio = sum(1 for c in sample if ord(c) < 128) / max(1, len(sample))
    return ascii_ratio > 0.85


def have(source: str, uid: str) -> bool:
    return (CORPUS / source / f"{uid}.md").exists()


# ── spine terms ───────────────────────────────────────────────────────────────

def spine_terms() -> list[tuple[str, str]]:
    """(term, section) for every '- Name: gloss' line in 00_SPINE.md."""
    out: list[tuple[str, str]] = []
    section = ""
    for line in SPINE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        if section.startswith("Added by the crawl"):
            continue
        m = re.match(r"^- (.+?)(?: \(original\))?: ", line)
        if m:
            out.append((m.group(1).strip(), section))
    return out


def term_variants(term: str) -> list[str]:
    parts = [p.strip() for p in re.split(r" / |/", term)]
    out = []
    for p in parts:
        p = re.sub(r"\s*\(.*?\)\s*", " ", p).strip()
        if p and p.lower() not in ("original",):
            out.append(p)
    return out or [term]


# ── wikipedia / wikibooks ─────────────────────────────────────────────────────

def mw_api(host: str) -> str:
    return f"https://{host}/w/api.php"


def mw_extract(host: str, title: str) -> Optional[tuple[str, str, str]]:
    r = fetch(mw_api(host), params={
        "action": "query", "prop": "extracts|info", "explaintext": 1, "exlimit": 1,
        "redirects": 1, "inprop": "url", "titles": title, "format": "json", "formatversion": 2,
    })
    if not r:
        return None
    pages = r.json().get("query", {}).get("pages", [])
    if not pages or pages[0].get("missing"):
        return None
    p = pages[0]
    return p.get("title", title), p.get("fullurl", ""), p.get("extract", "")


def mw_search_top(host: str, q: str) -> Optional[str]:
    r = fetch(mw_api(host), params={"action": "query", "list": "search", "srsearch": q,
                                    "srlimit": 1, "format": "json", "formatversion": 2})
    if not r:
        return None
    hits = r.json().get("query", {}).get("search", [])
    return hits[0]["title"] if hits else None


def mw_links(host: str, title: str, limit: int = 500) -> list[str]:
    out: list[str] = []
    params = {"action": "query", "prop": "links", "pllimit": "max", "plnamespace": 0,
              "titles": title, "format": "json", "formatversion": 2}
    while len(out) < limit:
        r = fetch(mw_api(host), params=params)
        if not r:
            break
        j = r.json()
        for p in j.get("query", {}).get("pages", []):
            out += [l["title"] for l in p.get("links", [])]
        if "continue" in j:
            params.update(j["continue"])
        else:
            break
    return out[:limit]


def mw_prefix(host: str, prefix: str, limit: int = 400) -> list[str]:
    out: list[str] = []
    params = {"action": "query", "list": "prefixsearch", "pssearch": prefix, "pslimit": "max",
              "format": "json", "formatversion": 2}
    while len(out) < limit:
        r = fetch(mw_api(host), params=params)
        if not r:
            break
        j = r.json()
        out += [h["title"] for h in j.get("query", {}).get("prefixsearch", [])]
        if "continue" in j:
            params.update(j["continue"])
        else:
            break
    return out[:limit]


def crawl_mediawiki(source: str, host: str, titles: list[str], license: str, cap: int) -> int:
    seen: set[str] = set()
    n = 0
    for t in titles:
        if n >= cap:
            break
        key = t.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        url = f"https://{host}/wiki/{urllib.parse.quote(t.replace(' ', '_'))}"
        uid = uid_for(url)
        if have(source, uid):
            n += 1
            continue
        got = mw_extract(host, t)
        if not got:
            log(f"  miss {t}")
            continue
        real_title, real_url, text = got
        uid2 = uid_for(real_url or url)
        if have(source, uid2):
            n += 1
            continue
        d = Doc(uid2, source, real_url or url, real_title, license, text, tag=t)
        if d.save():
            n += 1
            log(f"  {source} {n}: {real_title} ({len(text)} chars)")
    return n


def wikipedia(cap: int) -> None:
    host = "en.wikipedia.org"
    titles = list(SOURCES["wikipedia_seed_titles"])
    # Wikimedia rate-limits anonymous API clients to roughly 500 requests an hour, so the
    # per-spine-term search and the one-hop link expansion are off by default: the seed list
    # already names an article for nearly every spine term. WIKI_EXPAND=1 turns them back on.
    if os.environ.get("WIKI_EXPAND"):
        for term, _ in spine_terms():
            for v in term_variants(term):
                hit = mw_search_top(host, v + " film")
                if hit:
                    titles.append(hit)
        for t in SOURCES["wikipedia_expand_from"]:
            links = mw_links(host, t)
            titles += [l for l in links if not re.match(r"^(List of|Category:|Wikipedia:|Help:)", l)]
            log(f"  expanded {t}: +{len(links)}")
    log(f"wikipedia: {len(titles)} candidate titles")
    crawl_mediawiki("wikipedia", host, titles, "cc", cap)


def wikibooks(cap: int) -> None:
    host = "en.wikibooks.org"
    titles: list[str] = []
    for p in SOURCES["wikibooks_prefixes"]:
        titles += mw_prefix(host, p)
    log(f"wikibooks: {len(titles)} pages")
    crawl_mediawiki("wikibooks", host, titles, "cc", cap)


# ── gutenberg / archive.org ───────────────────────────────────────────────────

def gutenberg(cap: int) -> None:
    n = 0
    seen: set[int] = set()
    # gutendex and gutenberg.org have both been unreachable from here (timeout / 503,
    # 2026-11-27); probe once with a short timeout and skip the source instead of hanging.
    try:
        probe = SESSION.get("https://gutendex.com/books", params={"search": "poetics"}, timeout=8)
        probe.raise_for_status()
    except requests.RequestException as e:
        log(f"  gutendex unreachable ({e.__class__.__name__}); skipping gutenberg. The same public-domain "
            f"books are searched on archive.org instead.")
        return
    for q in SOURCES["gutenberg_queries"]:
        if n >= cap:
            break
        r = fetch("https://gutendex.com/books", params={"search": q, "languages": "en"}, timeout=10)
        if not r:
            continue
        for b in r.json().get("results", [])[:3]:
            bid = b["id"]
            if bid in seen:
                continue
            seen.add(bid)
            fmts = b.get("formats", {})
            txt = next((u for k, u in fmts.items() if k.startswith("text/plain")), None)
            if not txt:
                continue
            url = f"https://www.gutenberg.org/ebooks/{bid}"
            uid = uid_for(url)
            if have("gutenberg", uid):
                n += 1
                continue
            rr = fetch(txt, timeout=60)
            if not rr:
                continue
            text = rr.text
            # strip the Gutenberg header/footer
            m = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", text, re.S)
            if m:
                text = text[m.end():]
            m = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", text)
            if m:
                text = text[:m.start()]
            authors = ", ".join(a.get("name", "") for a in b.get("authors", []))
            d = Doc(uid, "gutenberg", url, b.get("title", q), "cc", text, tag=q,
                    meta={"authors": authors, "gutenberg_id": bid, "query": q})
            if d.save():
                n += 1
                log(f"  gutenberg {n}: {b.get('title')} / {authors} ({len(text)} chars)")


def archive(cap: int) -> None:
    n = 0
    seen: set[str] = set()
    for q in SOURCES["archive_org_queries"]:
        if n >= cap:
            break
        r = fetch("https://archive.org/advancedsearch.php", params={
            "q": f'({q}) AND mediatype:texts', "fl[]": ["identifier", "title", "creator", "year"],
            "rows": 3, "output": "json", "sort[]": "downloads desc"})
        if not r:
            continue
        for d0 in r.json().get("response", {}).get("docs", []):
            ident = d0["identifier"]
            if ident in seen:
                continue
            seen.add(ident)
            url = f"https://archive.org/details/{ident}"
            uid = uid_for(url)
            if have("archive", uid):
                n += 1
                continue
            meta = fetch(f"https://archive.org/metadata/{ident}/files")
            if not meta:
                continue
            files = meta.json().get("result", [])
            txt = next((f["name"] for f in files if f["name"].endswith("_djvu.txt")), None)
            if not txt:
                continue
            rr = fetch(f"https://archive.org/download/{ident}/{urllib.parse.quote(txt)}", timeout=90)
            if not rr:
                continue
            title = d0.get("title") if isinstance(d0.get("title"), str) else str(d0.get("title"))
            creator = d0.get("creator")
            creator = ", ".join(creator) if isinstance(creator, list) else (creator or "")
            d = Doc(uid, "archive", url, title, "ref", rr.text, tag=q,
                    meta={"creator": creator, "year": d0.get("year", ""), "query": q,
                          "note": "archive.org scan; copyright status varies, treat as reference only"})
            if d.save():
                n += 1
                log(f"  archive {n}: {title} / {creator} ({len(rr.text)} chars)")


# ── web ───────────────────────────────────────────────────────────────────────

def html_to_text(html: str, url: str) -> tuple[str, str]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    title = (soup.title.string or "").strip() if soup.title and soup.title.string else url
    for t in soup(["script", "style", "noscript", "svg", "nav", "footer", "header", "aside", "form",
                   "iframe", "button", "figure"]):
        t.decompose()
    for sel in ["[role=navigation]", ".sidebar", ".nav", ".menu", ".comments", "#comments",
                ".share", ".related", ".newsletter", ".cookie", ".ad", ".advert"]:
        for t in soup.select(sel):
            t.decompose()
    cands = soup.select("article") or soup.select("main") or soup.select("[role=main]") \
        or soup.select("#content, .content, .post, .entry-content, .article-body, #main-article")
    root = max(cands, key=lambda c: len(c.get_text(" ", strip=True))) if cands else soup.body or soup
    # keep headings/paragraph structure
    parts: list[str] = []
    for el in root.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote", "pre", "td", "dt", "dd"]):
        s = el.get_text(" ", strip=True)
        if not s:
            continue
        if el.name.startswith("h"):
            parts.append("\n" + "#" * int(el.name[1]) + " " + s + "\n")
        elif el.name == "li":
            parts.append("- " + s)
        elif el.name == "pre":
            parts.append("\n```\n" + el.get_text() + "\n```\n")
        else:
            parts.append(s)
    text = "\n".join(parts)
    if len(text) < MIN_CHARS:
        text = root.get_text("\n", strip=True)
    return title, text


def web(cap: int) -> None:
    n = 0
    for item in SOURCES["web_urls"]:
        if n >= cap:
            break
        url, lic, tag = item["url"], item.get("lic", "ref"), item.get("tag", "")
        uid = uid_for(url)
        if have("web", uid):
            n += 1
            continue
        r = fetch(url, timeout=40)
        if not r:
            log(f"  miss {tag}: {url}")
            continue
        ctype = r.headers.get("Content-Type", "")
        if "html" in ctype:
            title, text = html_to_text(r.text, url)
        else:
            text = r.text
            title = tag or url.rsplit("/", 1)[-1]
        d = Doc(uid, "web", url, title, lic, text, tag=tag, meta={"content_type": ctype.split(";")[0]})
        if d.save():
            n += 1
            log(f"  web {n}: {tag} ({len(text)} chars)")
        else:
            log(f"  thin {tag} ({len(text)} chars)")


# ── youtube transcripts ───────────────────────────────────────────────────────

def _json3_to_transcript(j: dict, step_s: float = 20.0) -> str:
    """Collapse a json3 caption file into [mm:ss] paragraphs of about step_s seconds."""
    events = j.get("events", [])
    paras: list[str] = []
    cur_words: list[str] = []
    cur_t0 = None
    for e in events:
        segs = e.get("segs")
        if not segs:
            continue
        t = e.get("tStartMs", 0) / 1000.0
        s = "".join(seg.get("utf8", "") for seg in segs).replace("\n", " ").strip()
        if not s:
            continue
        if cur_t0 is None:
            cur_t0 = t
        if t - cur_t0 >= step_s and cur_words:
            paras.append(f"[{int(cur_t0)//60:02d}:{int(cur_t0)%60:02d}] " + " ".join(cur_words))
            cur_words, cur_t0 = [], t
        cur_words.append(s)
    if cur_words and cur_t0 is not None:
        paras.append(f"[{int(cur_t0)//60:02d}:{int(cur_t0)%60:02d}] " + " ".join(cur_words))
    txt = "\n\n".join(paras)
    return re.sub(r"\s+", " ", txt).replace(" [", "\n\n[").strip()


def youtube(cap: int) -> None:
    import tempfile
    import yt_dlp

    n = 0
    seen: set[str] = set()
    tmp = Path(tempfile.mkdtemp(prefix="film_crawl_subs_"))
    search_opts = {"quiet": True, "no_warnings": True, "noprogress": True, "extract_flat": True, "skip_download": True}
    for item in SOURCES["youtube_queries"]:
        if n >= cap:
            break
        q, k, tag = item["q"], int(item.get("n", 10)), item.get("tag", "")
        try:
            with yt_dlp.YoutubeDL({**search_opts, "playlistend": k}) as ydl:
                info = ydl.extract_info(f"ytsearch{k}:{q}", download=False)
        except Exception as e:  # noqa: BLE001
            log(f"  search failed {q}: {e}")
            continue
        for ent in info.get("entries") or []:
            if n >= cap:
                break
            if not ent or not ent.get("id") or ent["id"] in seen:
                continue
            vid = ent["id"]
            dur = ent.get("duration") or 0
            if dur and dur > 75 * 60:
                continue
            seen.add(vid)
            url = f"https://www.youtube.com/watch?v={vid}"
            uid = uid_for(url)
            if have("youtube", uid):
                n += 1
                continue
            out = tmp / vid
            opts = {
                "quiet": True, "no_warnings": True, "noprogress": True, "skip_download": True,
                "writesubtitles": True, "writeautomaticsub": True,
                "subtitleslangs": ["en", "en-orig", "en-US", "en-GB"], "subtitlesformat": "json3",
                "outtmpl": str(out), "sleep_interval_subtitles": 1,
            }
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    full = ydl.extract_info(url, download=True)
            except Exception as e:  # noqa: BLE001
                log(f"  subs failed {vid}: {str(e)[:120]}")
                continue
            subfile = next(iter(sorted(tmp.glob(f"{vid}*.json3"))), None)
            if not subfile:
                log(f"  no english subs {vid} {ent.get('title')}")
                continue
            try:
                text = _json3_to_transcript(json.loads(subfile.read_text(encoding="utf-8")))
            except Exception:  # noqa: BLE001
                continue
            title = full.get("title") or ent.get("title") or vid
            d = Doc(uid, "youtube", url, title, "ref", text, tag=tag, meta={
                "channel": full.get("channel") or full.get("uploader") or "",
                "duration_s": full.get("duration") or dur, "views": full.get("view_count"),
                "upload_date": full.get("upload_date"), "query": q,
                "description": (full.get("description") or "")[:1500],
                "chapters": [c.get("title") for c in (full.get("chapters") or [])][:40],
            })
            if d.save():
                n += 1
                log(f"  youtube {n}: {title[:70]} / {d.meta['channel']} ({len(text)} chars)")
            time.sleep(1.0)


# ── index ─────────────────────────────────────────────────────────────────────

def read_header(p: Path) -> dict:
    head: dict = {}
    with p.open(encoding="utf-8") as f:
        first = f.readline()
        if first.strip() != "---":
            return head
        for line in f:
            if line.strip() == "---":
                break
            k, _, v = line.partition(": ")
            try:
                head[k.strip()] = json.loads(v)
            except json.JSONDecodeError:
                head[k.strip()] = v.strip()
    return head


def index() -> None:
    terms = spine_terms()
    # plain substring counts on the first 400k characters: a regex per term over book-length
    # archive.org scans made this step take many minutes (found 2026-11-27)
    variants = {t: [v.lower() for v in term_variants(t)] for t, _ in terms}
    catalog: list[dict] = []
    by_topic: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for p in sorted(CORPUS.glob("*/*.md")):
        head = read_header(p)
        if not head:
            continue
        text = p.read_text(encoding="utf-8")[:400_000].lower()
        topics: dict[str, int] = {}
        for t, vs in variants.items():
            c = sum(text.count(v) for v in vs)
            if c:
                topics[t] = c
        head["path"] = str(p.relative_to(KNOW)).replace("\\", "/")
        head["topics"] = sorted(topics, key=topics.get, reverse=True)[:25]
        head.pop("meta_description", None)
        catalog.append(head)
        for t, c in topics.items():
            by_topic[t].append((c, head["uid"]))
    (CORPUS / "catalog.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False), encoding="utf-8")
    ranked = {t: [u for _, u in sorted(v, reverse=True)[:40]] for t, v in by_topic.items()}
    (CORPUS / "index_by_topic.json").write_text(json.dumps(ranked, indent=1, ensure_ascii=False), encoding="utf-8")
    by_src = defaultdict(int)
    chars = 0
    for c in catalog:
        by_src[c["source"]] += 1
        chars += int(c.get("chars", 0))
    uncovered = [t for t, _ in terms if t not in ranked]
    summary = {"documents": len(catalog), "by_source": dict(by_src), "chars": chars,
               "spine_terms": len(terms), "terms_with_sources": len(ranked), "terms_without": uncovered,
               "built": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (CORPUS / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"index: {len(catalog)} docs, {chars/1e6:.1f} M chars, {len(ranked)}/{len(terms)} terms covered; "
        f"uncovered: {len(uncovered)} (first: {uncovered[:12]})")


# ── main ──────────────────────────────────────────────────────────────────────

RUNNERS = {"wikipedia": wikipedia, "wikibooks": wikibooks, "gutenberg": gutenberg,
           "archive": archive, "web": web, "youtube": youtube}


def main() -> None:
    global LOG
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sources", nargs="+", help="all | index | " + " ".join(RUNNERS))
    ap.add_argument("--max", type=int, default=100000, help="cap per source")
    a = ap.parse_args()
    CORPUS.mkdir(parents=True, exist_ok=True)
    if LOG is None:
        LOG = open(CORPUS / "crawl.log", "a", encoding="utf-8")
    wanted = list(RUNNERS) if "all" in a.sources else [s for s in a.sources if s in RUNNERS]
    for s in wanted:
        log(f"== {s} ==")
        t0 = time.time()
        try:
            RUNNERS[s](a.max)
        except KeyboardInterrupt:
            log("interrupted")
            break
        except Exception as e:  # noqa: BLE001
            log(f"!! {s} crashed: {e!r}")
        log(f"== {s} done in {time.time()-t0:.0f}s ==")
    index()


if __name__ == "__main__":
    main()
