# Reading the web

Which tool reads which source, why it matters, and what to record beside a fetch. Read this before fetching anything (AGENTS.md §13).

## The tools and their limits

- **`webfetch` reads pages, not PDFs.** Its “no readable text” answer on a PDF means it tried to read binary bytes as text — not that the document is unreadable. Get the PDF file, then read it with the `read` tool (PDF-capable) or a browser.
- **The browser (`browse` MCP / browser namespace in opencode)** is the tool for anything with layout, pagination, JavaScript, or scanned pages: statute PDFs on the Gazette, E-Library pages with their tables, lexifina's repo pages. Screenshots are evidence of layout and printed page numbers; an image-only page needs **two independent readings** before anything on it becomes a quotation (browser screenshot + OCR, or browser + a second reader).
- **`websearch` finds addresses; it is never a source.** Never quote a search snippet. If a tool answers “no readable text”, say which tool said it and get the document another way before recording anything about it.
- **Plain HTTP fetchers (urllib/curl)** are transport, not reading: they may be blocked (403s are routine — the Gazette blocks non-browser agents; policy-blocked hosts fail differently per tool). A 403 from one transport is not evidence the document doesn't exist; try the browser and record both outcomes.

## What to record for every source

In `data/manifest.json`, per source: url, retrieval date, http status, content type, byte length, sha256, **the tool that read it** (and transport if different), printed page numbers *as printed* for PDFs (with the edition/date, never a bare number), whether pages had a text layer or were image-only, and — for image-only quotations — the second reading's tool and result.

## Page numbers are per edition

A Gazette PDF, an E-Library HTML page and a lexifina markdown file of the same law have no shared pagination. Cite `(source, printed page)` or `(source, provision id)` — never a bare page number. Statute citations in this project key on `(law id, provision)` first; pages are provenance, not identity.

## Certificates and mirrors

If a host's TLS certificate is broken (wrong-hostname certs happen), record the exact error, cross-check the document on an independent mirror (e.g. Calaméo/Internet Archive for a publisher's PDF), and only then fetch with verification relaxed — with the relaxation itself recorded in the manifest entry. A hash pins the bytes either way; the relaxation must never be silent.
