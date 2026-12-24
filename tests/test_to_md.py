import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import to_md  # noqa: E402


def run(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = to_md.main(list(args))
    return code, buf.getvalue()


class ToMdTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.out = str(self.d / "out")

    def tearDown(self):
        self.tmp.cleanup()

    def test_xlsx_converted_to_table(self):
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.append(["urun", "fiyat"])
        wb.active.append(["elma", 12])
        p = self.d / "s.xlsx"
        wb.save(p)
        code, out = run(str(p), "--out", self.out)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("OK "), out)
        md = next(Path(self.out).glob("s-*.md")).read_text(encoding="utf-8")
        self.assertIn("elma", md)
        self.assertIn("|", md)

    def test_pptx_text_extracted(self):
        from pptx import Presentation
        pr = Presentation()
        s = pr.slides.add_slide(pr.slide_layouts[1])
        s.shapes.title.text = "Ceyrek Hedefleri"
        p = self.d / "d.pptx"
        pr.save(p)
        code, out = run(str(p), "--out", self.out)
        self.assertEqual(code, 0, out)
        self.assertIn("Ceyrek Hedefleri", next(Path(self.out).glob("d-*.md")).read_text(encoding="utf-8"))

    def test_pdf_text_and_page_estimate(self):
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.backends.backend_pdf import PdfPages
        import matplotlib.pyplot as plt
        p = self.d / "r.pdf"
        with PdfPages(p) as pdf:
            fig = plt.figure()
            for i in range(30):
                fig.text(0.05, 0.97 - i * 0.032, f"Line {i} quarterly revenue grew in region {i}")
            pdf.savefig(fig)
            plt.close(fig)
        code, out = run(str(p), "--out", self.out)
        self.assertEqual(code, 0, out)
        self.assertIn("1 pages", out)
        self.assertIn("1568 image tok", out)
        self.assertNotIn("WARN", out)

    def test_blank_pdf_warns_scanned(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        p = self.d / "blank.pdf"
        fig = plt.figure()
        fig.savefig(p)
        plt.close(fig)
        code, out = run(str(p), "--out", self.out)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("WARN"), out)
        self.assertIn("scanned", out)

    def test_cache_reused_then_force(self):
        p = self.d / "h.html"
        p.write_text("<h1>Baslik</h1><p>metin</p>", encoding="utf-8")
        self.assertTrue(run(str(p), "--out", self.out)[1].startswith("OK"))
        self.assertTrue(run(str(p), "--out", self.out)[1].startswith("CACHED"))
        self.assertTrue(run(str(p), "--out", self.out, "--force")[1].startswith("OK"))

    def test_text_file_skipped(self):
        p = self.d / "a.py"
        p.write_text("print(1)", encoding="utf-8")
        code, out = run(str(p), "--out", self.out)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("SKIP"))
        self.assertFalse(Path(self.out).exists())

    def test_url_refused_and_missing_file_fail(self):
        code, out = run("https://example.com/x.pdf", str(self.d / "nope.docx"), "--out", self.out)
        self.assertEqual(code, 1)
        self.assertIn("URLs are refused", out)
        self.assertIn("not found", out)

    def test_output_never_next_to_source(self):
        p = self.d / "h.html"
        p.write_text("<p>x</p>", encoding="utf-8")
        run(str(p), "--out", self.out)
        self.assertEqual(sorted(x.name for x in self.d.iterdir()), ["h.html", "out"])


if __name__ == "__main__":
    unittest.main()
