"""ReelFix to_md: convert local documents to Markdown with MarkItDown before reading them.

Usage: python to_md.py FILE [FILE ...] [--out DIR] [--force]

Prints one line per file: OK / CACHED / SKIP / WARN / ERROR. Exit code 1 if any file failed.
Local files only (no URLs). Output goes to ~/.cache/reelfix-md by default, never next to the source.
"""
import argparse
import hashlib
import sys
from pathlib import Path

TEXT_EXT = {".md", ".txt", ".csv", ".tsv", ".json", ".jsonl", ".yaml", ".yml", ".toml", ".xml",
            ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".kt", ".c", ".h", ".cpp", ".cs", ".go",
            ".rs", ".rb", ".php", ".sh", ".ps1", ".sql", ".ini", ".cfg", ".log"}
PDF_IMAGE_TOK = 1568  # max visual tokens per PDF page (Anthropic PDF support docs)
SCANNED_CHARS_PER_PAGE = 200
DEFAULT_OUT = Path.home() / ".cache" / "reelfix-md"


def est_tokens(chars: int) -> int:
    return max(1, chars // 4)


def pdf_pages(path: Path):
    try:
        from pypdf import PdfReader
        return len(PdfReader(str(path)).pages)
    except Exception:
        return None


def convert(arg: str, out_dir: Path, force: bool, md=None):
    if "://" in arg:
        return "ERROR", f"{arg} | URLs are refused: download the file yourself or use defuddle/browser"
    path = Path(arg)
    if not path.is_file():
        return "ERROR", f"{path} | not found"
    ext = path.suffix.lower()
    if ext in TEXT_EXT:
        return "SKIP", f"{path} | already text: Read it directly (Grep first, then a line range)"
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()[:10]
    out = out_dir / f"{path.stem}-{digest}.md"
    status = "CACHED"
    if force or not out.is_file():
        if md is None:
            from markitdown import MarkItDown
            md = MarkItDown(enable_plugins=False)
        text = md.convert(str(path)).text_content or ""
        out_dir.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        status = "OK"
    chars = len(out.read_text(encoding="utf-8"))
    tok = est_tokens(chars)
    msg = f"{path} -> {out} | src {len(data) // 1024} KB, md {chars} chars ~{tok} tok"
    if ext == ".pdf":
        pages = pdf_pages(path)
        if pages:
            msg += f" | {pages} pages; PDF via Read ~ text + up to {pages * PDF_IMAGE_TOK} image tok"
            if chars < pages * SCANNED_CHARS_PER_PAGE:
                return "WARN", msg + " | little text: likely scanned/image PDF, the MD misses content; Read the PDF pages instead (or markitdown-ocr)"
    elif chars == 0:
        return "WARN", msg + " | empty output: format unsupported or the file has no text"
    return status, msg


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--force", action="store_true", help="reconvert even if cached")
    a = ap.parse_args(argv)
    out_dir = Path(a.out).expanduser()
    failed = False
    md = None
    for f in a.files:
        try:
            status, msg = convert(f, out_dir, a.force, md)
        except Exception as e:  # report and continue; exit code says it failed
            status, msg = "ERROR", f"{f} | {type(e).__name__}: {e}"
        failed |= status == "ERROR"
        print(f"{status} {msg}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
