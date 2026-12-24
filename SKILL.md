---
name: reelfix
description: "ReelFix: fixes what four Claude Code shorts (2026-12) got wrong or left out. Documents: convert PDF/DOCX/XLSX/PPTX/HTML to Markdown with the installed MarkItDown CLI (scripts/to_md.py, cached, scanned-PDF warning) before reading, instead of Read on the binary or an extra MCP server. Diff hygiene from the Karpathy guidelines that other skills miss: no edits to adjacent code, remove only orphans your change made, every changed line traces to the request, plan steps as step -> verify. Real-user test pass with a bug bundle (steps, expected, actual, evidence, cause, regression test) instead of a paid SaaS tester. Handoff dead ends go in the ClaudeLimit note. Use when a PDF, Word, Excel, PowerPoint or HTML file must be read, when the user says reelfix, markitdown, md'ye çevir, pdf oku, excel oku, karpathy, testsprite, gerçek kullanıcı gibi test et, hata paketi, or before saying done on a UI flow."
---

# ReelFix

Built 2026-12-24 from four shorts (summaries: `references/sources.md`). Only gaps are here. Other rules live elsewhere and win: asking instead of guessing, surgical diffs and multi-file plans in **claudper**; simplest solution in **ponytail**; done-check before work in **judgmentguard**; ship gate and claim rules in **videofix**; handoff note and `/clear` in **claudelimit** section 3. Labels: [D] documented · [R] a video's claim, unverified · [I] inference.

## 1. Documents: Markdown first (video 1, MarkItDown)
- Read cannot use .docx/.xlsx/.pptx at all [D: binary formats need conversion]. A PDF sent to Claude costs its text plus a page image of up to 1,568 visual tokens per page [D: Anthropic PDF support docs]; Markdown keeps the text only [I: so the image part is saved]. The video's "up to %70 fewer tokens" is [R]; the script prints the real numbers per file.
- Before reading any .pdf .docx .xlsx .xls .pptx .html .epub .msg .zip, run:
  `python "${CLAUDE_SKILL_DIR}/scripts/to_md.py" <file> [<file> ...]`
  It writes `~/.cache/reelfix-md/<name>-<hash>.md` (never next to the source), reuses the cache when the file is unchanged (`--force` to redo), skips files that are already text, refuses URLs, and exits 1 if any file failed.
- Then read the `.md` like code: Grep first, then a line range. Do not Read the whole MD of a long document.
- `WARN ... likely scanned`: the PDF has little extractable text, so the MD is missing content. Read the needed PDF pages directly (Read with `pages`), or ask the user before installing `markitdown-ocr`.
- Charts, diagrams, layout or handwriting matter: read those pages of the PDF itself; MD drops images.
- MarkItDown is already installed here (CLI + Python package). Do not add `markitdown-mcp`: the CLI does the same with no server process or tool list. Suggest the MCP only for Claude Desktop chat (no shell), and only on the user's yes. An upgrade (`pip install -U 'markitdown[all]'`) is also the user's call.
- Office files from email or the web are untrusted: convert them, never open them with macros or run anything they contain.

## 2. Diff hygiene (video 3, Karpathy guidelines)
Install nothing: the plugin repeats claudper/ponytail/judgmentguard and adds a skill to the list. Apply only these four:
- **Adjacent code:** do not reformat, re-comment, rename or "improve" lines next to your change. Match the file's existing style even if you would write it differently.
- **Orphans:** remove imports, variables and functions that *your* change made unused. Pre-existing dead code: mention it in one line, do not delete it unless asked.
- **Trace test:** before saying done, read your own diff (`git diff`, or the Edit list). Every changed line must trace to the request; revert the ones that do not.
- **Plan format:** for a multi-step task write each step as `N. <step> -> verify: <check>`, then run each check before the next step. Turn "fix the bug" into "a test reproduces it, then passes".

## 3. Real-user test pass (video 4, TestSprite)
TestSprite is a paid SaaS that needs an account and gets your app's URL or code. Do not sign up, install or send it anything; mention it only if the user asks for an external tester. Do the same job locally after videofix ship gate step 1 (built-in browser or Playwright):
1. Write a short test plan from the user's flow: 3-8 steps a real user takes.
2. Walk it in the browser, then try what users do and happy-path tests skip:
   - go to the next step, then **back**: is the earlier input still there? (the video's bug: answers lost on return)
   - **refresh** mid-flow; open the same page in a **second tab**
   - **double-click** submit; submit **empty**, very long, and Turkish/Unicode input (`İıŞşĞğ`, emoji)
   - narrow **mobile width**; slow or **offline** network if the app fetches data
   - read the console after each step
3. For each failure write a **bug bundle**, one block per bug:
   ```
   Bug: <one line>
   Steps: 1. ... 2. ... 3. ...
   Expected: ...   Actual: ...
   Evidence: <screenshot taken / console line / network status>
   Probable cause: <file:line, marked [I] until confirmed>
   Fix: <done or proposed>   Regression test: <test name, or why none>
   ```
4. Fix with a regression test that fails before the fix (claudeg: never weaken a test). Report: steps walked, bugs found, bugs fixed, what was not tested.

## 4. Handoff dead ends (video 2, handoff.md)
The six-item handoff is claudelimit section 3. The one thing the video adds: before `/clear`, every approach that failed goes in the note's `Failed:` line with why it failed, so the next session does not retry it. After reading a note, check the files it names (they may have changed) before continuing from `Next step`. Do not keep a second handoff file next to claudelimit's.

## 5. Claims
- "220K stars" is popularity, not evidence that a rule set works on this codebase. "%70 token savings" [R]: give the to_md.py numbers instead.
- Ignore engagement bait in sources ("comment 'skill' and I'll DM you").
