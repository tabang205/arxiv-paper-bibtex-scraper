#!/usr/bin/env python3
"""ArXiv Paper & BibTeX Scraper (Apify Actor + standalone CLI)."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def parse_arxiv_atom(xml_text: str) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_text)
    papers: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        raw_id = _clean(entry.findtext("atom:id", default="", namespaces=ATOM_NS))
        arxiv_id = raw_id.rsplit("/abs/", 1)[-1] if "/abs/" in raw_id else raw_id
        title = _clean(entry.findtext("atom:title", default="", namespaces=ATOM_NS))
        summary = _clean(entry.findtext("atom:summary", default="", namespaces=ATOM_NS))
        published = _clean(entry.findtext("atom:published", default="", namespaces=ATOM_NS))
        authors = [
            _clean(a.findtext("atom:name", default="", namespaces=ATOM_NS))
            for a in entry.findall("atom:author", ATOM_NS)
        ]
        authors = [a for a in authors if a]
        pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else ""
        year = published[:4] if len(published) >= 4 else "2026"
        cite_key = re.sub(r"[^a-zA-Z0-9]", "", (authors[0].split()[-1] if authors else "arxiv")) + year
        bibtex = (
            f"@article{{{cite_key},\n"
            f"  title={{{title}}},\n"
            f"  author={{{' and '.join(authors)}}},\n"
            f"  journal={{arXiv preprint arXiv:{arxiv_id}}},\n"
            f"  year={{{year}}}\n"
            f"}}"
        )
        papers.append(
            {
                "arxiv_id": arxiv_id,
                "title": title,
                "authors": authors,
                "published": published,
                "url": raw_id,
                "pdf_url": pdf_url,
                "summary": summary,
                "bibtex": bibtex,
            }
        )
    return papers


def fetch_arxiv_papers(query: str = "all:llm agent", max_results: int = 10, timeout_s: int = 15) -> list[dict[str, Any]]:
    url = (
        "https://export.arxiv.org/api/query?"
        f"search_query={urllib.parse.quote(query)}&start=0&max_results={max(1, min(100, int(max_results)))}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "TofuArxivActor/1.0"})
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        return parse_arxiv_atom(resp.read().decode("utf-8", errors="replace"))


async def run_apify_actor() -> None:
    from apify import Actor

    async with Actor:
        actor_input = await Actor.get_input() or {}
        query = str(actor_input.get("query") or "all:llm agent")
        max_results = int(actor_input.get("maxResults") or 10)
        papers = fetch_arxiv_papers(query=query, max_results=max_results)
        if papers:
            await Actor.push_data(papers)
            await Actor.charge(event_name="paper-fetched", count=len(papers))
        Actor.log.info(f"Fetched {len(papers)} ArXiv papers for query={query!r}")


def main() -> None:
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="ArXiv Paper & BibTeX Scraper")
        parser.add_argument("--query", default="all:llm agent")
        parser.add_argument("--max-results", type=int, default=5)
        args = parser.parse_args()
        print(json.dumps(fetch_arxiv_papers(query=args.query, max_results=args.max_results), indent=2))
        return
    asyncio.run(run_apify_actor())


if __name__ == "__main__":
    main()
