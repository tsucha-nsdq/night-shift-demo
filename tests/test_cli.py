import contextlib
import io
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from bookmemo.__main__ import main
from bookmemo.store import Book, Store


class FinishCliTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        path = Path(self.dir.name) / "books.json"
        self.store = Store(path)
        env = mock.patch.dict(os.environ, {"BOOKMEMO_FILE": str(path)})
        env.start()
        self.addCleanup(env.stop)

    def tearDown(self):
        self.dir.cleanup()

    def run_cli(self, *argv) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(list(argv))
        return out.getvalue()

    def test_add_finished_and_list(self):
        self.run_cli("add", "x", "--finished", "2026-12-01")
        self.assertIn("読了 2026-12-01", self.run_cli("list"))

    def test_list_unfinished_has_no_mark(self):
        self.run_cli("add", "x")
        self.assertNotIn("読了", self.run_cli("list"))

    def test_list_finished_only(self):
        self.run_cli("add", "読んだ", "--finished", "2026-12-01")
        self.run_cli("add", "まだ")
        out = self.run_cli("list", "--finished")
        self.assertIn("読んだ", out)
        self.assertNotIn("まだ", out)

    def test_list_without_flag_shows_all(self):
        self.run_cli("add", "読んだ", "--finished", "2026-12-01")
        self.run_cli("add", "まだ")
        out = self.run_cli("list")
        self.assertIn("読んだ", out)
        self.assertIn("まだ", out)

    def test_finish_defaults_to_today(self):
        self.run_cli("add", "x")
        self.run_cli("finish", "x")
        self.assertEqual(self.store.load(), [Book("x", finished=date.today().isoformat())])

    def test_finish_with_date(self):
        self.run_cli("add", "x")
        self.run_cli("finish", "x", "--date", "2026-11-30")
        self.assertEqual(self.store.load()[0].finished, "2026-11-30")

    def test_finish_missing(self):
        with self.assertRaises(SystemExit) as cm:
            self.run_cli("finish", "ない本")
        self.assertIn("見つからない", str(cm.exception.code))

    def test_bad_date_is_usage_error(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            self.run_cli("finish", "x", "--date", "2026/12/01")
        self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
