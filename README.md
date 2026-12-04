# ArXiv Paper & BibTeX Scraper

Queries the official ArXiv Atom API (`export.arxiv.org/api/query`) and returns structured paper metadata, direct PDF links, abstracts, and formatted `@article{...}` BibTeX citations.

## Input

- `query`: ArXiv search query string (for example `all:duckdb`, `cat:cs.AI`, or `ti:agent`).
- `maxResults`: Maximum number of papers to fetch (1 to 100).

## Output

Each dataset item includes `arxiv_id`, `title`, `authors`, `published`, `url`, `pdf_url`, `summary`, and `bibtex`.
