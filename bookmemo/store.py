import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path


@dataclass
class Book:
    title: str
    author: str = ""
    rating: int = 0  # 0 は未評価、1〜5
    finished: str = ""  # 読み終えた日（YYYY-MM-DD）。空は未読了


def check_date(s: str) -> None:
    """空（未読了）か YYYY-MM-DD の実在する日付だけ通す。"""
    if not s:
        return
    try:
        if len(s) != 10:  # 3.11 以降の fromisoformat は 20261201 なども通すので弾く
            raise ValueError
        date.fromisoformat(s)
    except ValueError:
        raise ValueError(f"日付は YYYY-MM-DD で：{s}") from None


class Store:
    def __init__(self, path: Path):
        self.path = Path(path)

    def load(self) -> list[Book]:
        if not self.path.exists():
            return []
        return [Book(**b) for b in json.loads(self.path.read_text(encoding="utf-8"))]

    def save(self, books: list[Book]) -> None:
        self.path.write_text(
            json.dumps([asdict(b) for b in books], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, book: Book) -> None:
        if not 0 <= book.rating <= 5:
            raise ValueError("rating は 0〜5")
        check_date(book.finished)
        books = self.load()
        books.append(book)
        self.save(books)

    def delete(self, title: str) -> int:
        """タイトルが一致する本を全部消して、消した冊数を返す。"""
        books = self.load()
        kept = [b for b in books if b.title != title]
        removed = len(books) - len(kept)
        if removed:
            self.save(kept)
        return removed

    def finish(self, title: str, day: str) -> int:
        """タイトルが一致する本に読み終えた日を付けて、付けた冊数を返す。"""
        check_date(day)
        books = self.load()
        n = 0
        for b in books:
            if b.title == title:
                b.finished = day
                n += 1
        if n:
            self.save(books)
        return n
