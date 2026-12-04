#!/usr/bin/env python3
"""Unit tests for ArXiv Paper & BibTeX Scraper."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.main import parse_arxiv_atom


def test_parse_arxiv_atom_extracts_bibtex() -> None:
    sample_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>http://arxiv.org/abs/2601.01234v1</id>
        <published>2026-01-15T10:00:00Z</published>
        <title>Fast DuckDB Pipelines</title>
        <summary>Zero-leakage tabular feature engineering.</summary>
        <author><name>Jane Doe</name></author>
      </entry>
    </feed>"""
    papers = parse_arxiv_atom(sample_xml)
    assert len(papers) == 1
    assert papers[0]["arxiv_id"] == "2601.01234v1"
    assert papers[0]["pdf_url"] == "https://arxiv.org/pdf/2601.01234v1.pdf"
    assert "@article{Doe2026," in papers[0]["bibtex"]
