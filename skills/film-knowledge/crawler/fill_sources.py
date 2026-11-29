#!/usr/bin/env python3
"""fill_sources.py: fill the **Sources.** line of every `### Term` section in the given docs
from corpus/index_by_topic.json (top N documents per spine term). Idempotent: a line that
already lists sources is rewritten from the current index; "none crawled yet" is kept when
the index has nothing for the term.

    python crawler/fill_sources.py docs/01_plot_archetypes.md docs/02_... [--top 5]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

KNOW = Path(__file__).resolve().parent.parent
CORPUS = KNOW / "corpus"


def read_header(p: Path) -> dict:
    head: dict = {}
    with p.open(encoding="utf-8") as f:
        if f.readline().strip() != "---":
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


def variants(term: str) -> list[str]:
    parts = [p.strip() for p in re.split(r" / |/", term)]
    out = []
    for p in parts:
        p = re.sub(r"\s*\(.*?\)\s*", " ", p).strip().lower()
        if p:
            out.append(p)
    return out or [term.lower()]


def scan(terms: list[str], cap: int = 400_000) -> tuple[dict, dict]:
    """Fast term -> [uid] index for just these terms: str.count over lowercased text (no regex),
    first `cap` chars of each document. The crawler's full index is exhaustive but slow on
    book-length archive.org scans; this is enough to cite."""
    index: dict[str, list[tuple[int, str]]] = {t: [] for t in terms}
    catalog: dict[str, dict] = {}
    for p in sorted(CORPUS.glob("*/*.md")):
        head = read_header(p)
        if not head:
            continue
        catalog[head["uid"]] = head
        text = p.read_text(encoding="utf-8")[:cap].lower()
        title = str(head.get("title", "")).lower()
        for t in terms:
            vs = variants(t)
            c = sum(text.count(v) for v in vs)
            # relevance gate (2026-11-27, after writers found wrong cites such as "Dramatic Irony"
            # under Butterfly lighting): a term mentioned twice in a 400k-character book is not a
            # source for it. Need at least 3 mentions, and a term in the title counts for a lot.
            if any(v in title for v in vs):
                c += 50
            if c >= 3:
                index[t].append((c, head["uid"]))
    return {t: [u for _, u in sorted(v, reverse=True)] for t, v in index.items()}, catalog


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--scan", action="store_true", help="build the index here instead of reading index_by_topic.json")
    a = ap.parse_args()
    paths = [(KNOW / d) if not Path(d).is_absolute() else Path(d) for d in a.docs]
    if a.scan:
        terms = []
        for p in paths:
            terms += re.findall(r"(?m)^### (.+)$", p.read_text(encoding="utf-8"))
        index, catalog = scan([t.strip() for t in terms])
    else:
        index = json.loads((CORPUS / "index_by_topic.json").read_text(encoding="utf-8"))
        catalog = {c["uid"]: c for c in json.loads((CORPUS / "catalog.json").read_text(encoding="utf-8"))}
    total_none = 0
    for p in paths:
        text = p.read_text(encoding="utf-8")
        sections = re.split(r"(?m)^(?=### )", text)
        out = []
        none_here = 0
        for sec in sections:
            m = re.match(r"### (.+)", sec)
            if not m:
                out.append(sec)
                continue
            term = m.group(1).strip()
            uids = index.get(term, [])[: a.top]
            if uids:
                items = []
                for u in uids:
                    c = catalog.get(u)
                    if not c:
                        continue
                    title = str(c.get("title", ""))[:60].replace("—", "-").replace("–", "-")
                    items.append(f"`{c['source']}/{u}` ({title}, {c.get('license', '?')})")
                line = "**Sources.** " + "; ".join(items) if items else "**Sources.** none crawled yet"
            else:
                line = "**Sources.** none crawled yet"
            if "none crawled yet" in line:
                none_here += 1
            sec = re.sub(r"(?m)^\*\*Sources\.\*\* .*$", lambda _: line, sec, count=1)
            out.append(sec)
        p.write_text("".join(out), encoding="utf-8")
        words = len(re.findall(r"\w+", "".join(out)))
        print(f"{p.name}: {words} words, {none_here} terms without sources")
        total_none += none_here
    print(f"total without sources: {total_none}")


if __name__ == "__main__":
    main()
