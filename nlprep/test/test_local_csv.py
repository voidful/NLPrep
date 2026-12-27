import csv
from contextlib import redirect_stdout
import io
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from nlprep.datasets import clas_csv, clas_udicstm
from nlprep.main import main
from nlprep.utils.pairslevel import splitData


class TestLocal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.input = self.root / "test.csv"
        self.input.write_text('好,1\n差,0\n"good, yes",007\n', encoding="utf-8-sig")
        self.args = ["--dataset", "clas_csv", "--infile", str(self.input)]

    def test_preview_without_writes(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            main(self.args + ["--preview", "2"])
        self.assertEqual(list(csv.reader(io.StringIO(buf.getvalue()))), [["好", "1"], ["差", "0"]])
        self.assertEqual(list(self.root.iterdir()), [self.input])

    def test_cli_stdout_is_csv_before_any_imports(self):
        result = subprocess.run([sys.executable, "-m", "nlprep", *self.args, "--preview", "2"],
                                check=True, capture_output=True, encoding="utf-8")
        self.assertIn("test: 3 rows", result.stderr)
        self.assertNotIn("LLM will not work", result.stderr)
        self.assertNotIn("PyTorch was not found", result.stderr)
        self.assertEqual(list(csv.reader(io.StringIO(result.stdout))), [["好", "1"], ["差", "0"]])

    def test_utility_diagnostics_do_not_become_data(self):
        result = subprocess.run([sys.executable, "-m", "nlprep", *self.args, "--preview", "2",
                                 "--util", "setMaxLen"], check=True, capture_output=True, encoding="utf-8")
        self.assertEqual(list(csv.reader(io.StringIO(result.stdout))), [["好", "1"], ["差", "0"]])
        self.assertIn("Num of data after", result.stderr)

    def test_output_keeps_commas_and_short_labels(self):
        out = self.root / "out"
        main(self.args + ["--outdir", str(out)])
        with (out / "test.csv").open(encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.reader(f)), [["好", "1"], ["差", "0"], ["good, yes", "007"]])
        with self.assertRaises(SystemExit):
            main(self.args + ["--outdir", str(self.root)])

    def test_preserve_text_for_preview_and_export(self):
        rows = [['實用,易懂', '正面'], ['換行\n  "測試" <b>', '007']]
        with self.input.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows(rows)
        preview = io.StringIO()
        with redirect_stdout(preview):
            main(self.args + ["--preview", "2", "--preserve-text"])
        self.assertEqual(list(csv.reader(io.StringIO(preview.getvalue()))), rows)
        out = self.root / "preserved"
        main(self.args + ["--outdir", str(out), "--preserve-text"])
        with (out / "test.csv").open(encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.reader(f)), rows)

        default = io.StringIO()
        with redirect_stdout(default):
            main(self.args + ["--preview", "1"])
        self.assertEqual(list(csv.reader(io.StringIO(default.getvalue()))), [["實 用 , 易 懂", "正 面"]])

    def test_preserve_text_is_specific_to_classification_csv(self):
        with self.assertRaises(SystemExit):
            main(["--dataset", "clas_udicstm", "--preview", "1", "--preserve-text"])

    def test_invalid_row(self):
        self.input.write_text("good,ok\nmissing\n")
        with self.assertRaisesRegex(ValueError, "test.csv:2"):
            clas_csv.toMiddleFormat(self.input)

    def test_udic_uses_source_not_first_word(self):
        pos, neg = self.root / "cached_a", self.root / "cached_b"
        pos.write_text("曾失望，現在喜歡\n好用\n好 用\n", encoding="utf-8")
        neg.write_text("故障\n\n", encoding="utf-8")
        self.assertEqual(clas_udicstm.toMiddleFormat([pos, neg]).pairs,
                         [["曾失望，現在喜歡", "positive"], ["好用", "positive"], ["故障", "negative"]])

    def test_split_uses_every_row_once(self):
        state = random.getstate()
        for size in range(103):
            pairs = list(range(size))
            chunks = splitData("demo", pairs)
            self.assertEqual(sorted(i for _, rows in chunks for i in rows), list(range(size)))
            self.assertEqual(pairs, list(range(size)))
            self.assertEqual(chunks, splitData("demo", pairs))
        self.assertEqual(state, random.getstate())
        with self.assertRaises(ValueError):
            splitData("demo", [1, 2], train_ratio=0.5)
