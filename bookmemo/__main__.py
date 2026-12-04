import argparse
import os
import sys
from datetime import date
from pathlib import Path

from .store import Book, Store, check_date


def _day(s: str) -> str:
    try:
        check_date(s)
    except ValueError as e:
        raise argparse.ArgumentTypeError(str(e)) from None
    return s


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="bookmemo")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="本を足す")
    a.add_argument("title")
    a.add_argument("--author", default="")
    a.add_argument("--rating", type=int, default=0)
    a.add_argument("--finished", type=_day, default="", help="読み終えた日（YYYY-MM-DD）")
    l = sub.add_parser("list", help="一覧を出す")
    l.add_argument("--finished", action="store_true", help="読み終えた本だけ出す")
    d = sub.add_parser("delete", help="本を消す（タイトルが一致するものを全部）")
    d.add_argument("title")
    f = sub.add_parser("finish", help="読み終えた日を記録する（タイトルが一致するものを全部）")
    f.add_argument("title")
    f.add_argument("--date", type=_day, default="", help="YYYY-MM-DD（省略すると今日）")
    args = p.parse_args(argv)

    store = Store(Path(os.environ.get("BOOKMEMO_FILE", "books.json")))
    if args.cmd == "add":
        store.add(Book(args.title, args.author, args.rating, args.finished))
        print(f"足した：{args.title}")
    elif args.cmd == "list":
        for b in store.load():
            if args.finished and not b.finished:
                continue
            stars = "★" * b.rating + "☆" * (5 - b.rating)
            done = f"  読了 {b.finished}" if b.finished else ""
            print(f"{stars}  {b.title}  {b.author}{done}")
    elif args.cmd == "finish":
        day = args.date or date.today().isoformat()
        n = store.finish(args.title, day)
        if n == 0:
            sys.exit(f"見つからない：{args.title}")
        print(f"読了：{args.title}（{day}）")
    elif args.cmd == "delete":
        n = store.delete(args.title)
        if n == 0:
            sys.exit(f"見つからない：{args.title}")
        print(f"消した：{args.title}（{n} 冊）")


if __name__ == "__main__":
    main()
