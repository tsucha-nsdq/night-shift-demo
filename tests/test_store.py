import tempfile
import unittest
from pathlib import Path

from bookmemo.store import Book, Store


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.dir.name) / "books.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_empty(self):
        self.assertEqual(self.store.load(), [])

    def test_add_and_load(self):
        self.store.add(Book("コンビニ人間", "村田沙耶香", 4))
        self.assertEqual(self.store.load(), [Book("コンビニ人間", "村田沙耶香", 4)])

    def test_rating_out_of_range(self):
        with self.assertRaises(ValueError):
            self.store.add(Book("x", rating=6))

    def test_delete(self):
        self.store.add(Book("コンビニ人間", "村田沙耶香", 4))
        self.store.add(Book("推し、燃ゆ", "宇佐見りん", 5))
        self.assertEqual(self.store.delete("コンビニ人間"), 1)
        self.assertEqual(self.store.load(), [Book("推し、燃ゆ", "宇佐見りん", 5)])

    def test_delete_duplicates(self):
        self.store.add(Book("x"))
        self.store.add(Book("x", rating=3))
        self.assertEqual(self.store.delete("x"), 2)
        self.assertEqual(self.store.load(), [])

    def test_delete_missing(self):
        self.assertEqual(self.store.delete("ない本"), 0)
        self.assertFalse(self.store.path.exists())

    def test_add_with_finished(self):
        self.store.add(Book("x", finished="2026-12-01"))
        self.assertEqual(self.store.load()[0].finished, "2026-12-01")

    def test_finished_bad_date(self):
        for bad in ["2026-13-01", "2026/12/01", "20261201", "きのう"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.store.add(Book("x", finished=bad))
        self.assertFalse(self.store.path.exists())

    def test_finish(self):
        self.store.add(Book("x"))
        self.store.add(Book("y"))
        self.assertEqual(self.store.finish("x", "2026-12-05"), 1)
        self.assertEqual(
            self.store.load(), [Book("x", finished="2026-12-05"), Book("y")]
        )

    def test_finish_missing(self):
        self.assertEqual(self.store.finish("ない本", "2026-12-05"), 0)
        self.assertFalse(self.store.path.exists())

    def test_finish_bad_date(self):
        self.store.add(Book("x"))
        with self.assertRaises(ValueError):
            self.store.finish("x", "2026-02-30")
        self.assertEqual(self.store.load(), [Book("x")])

    def test_load_old_file_without_finished(self):
        self.store.path.write_text(
            '[{"title": "x", "author": "a", "rating": 3}]', encoding="utf-8"
        )
        self.assertEqual(self.store.load(), [Book("x", "a", 3)])


if __name__ == "__main__":
    unittest.main()
