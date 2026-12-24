# ReelFix

A Claude Code skill that fixes what four Turkish Claude Code shorts (Dec 2026) got wrong or left out. It only covers gaps; rules already in ClaudPer, ponytail, JudgmentGuard, VideoFix and ClaudeLimit are not repeated.

| Video | Gap ReelFix closes |
|---|---|
| MarkItDown (PDF/Excel/slides to MD) | `scripts/to_md.py`: local CLI conversion, hash cache in `~/.cache/reelfix-md`, skips text files, refuses URLs, warns on scanned PDFs, prints token estimates. No MCP server needed. |
| handoff.md | Dead ends go in a `Failed:` line of the ClaudeLimit handoff note; check named files before continuing. |
| Karpathy guidelines | Only the missing four: no edits to adjacent code, remove only your own orphans, every changed line traces to the request, `step -> verify:` plans. |
| TestSprite 4.0 | Local real-user test pass (back/refresh/second tab/double submit/Unicode/mobile/offline) with a bug bundle, no SaaS account. |

## Install
Copy this folder to `~/.claude/skills/reelfix/`. Needs `pip install 'markitdown[all]'` (and `pypdf` for page counts).

```
python scripts/to_md.py report.pdf sales.xlsx
python -m unittest discover -s tests
```

Token facts: a PDF page sent to Claude costs its text plus an image of up to 1,568 visual tokens (Anthropic PDF support docs). The video's "up to 70%" is unverified; the script prints per-file numbers.

License: GPL-3.0
