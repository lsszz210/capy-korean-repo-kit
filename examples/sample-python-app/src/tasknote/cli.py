"""TaskNote — a tiny to-do memo CLI (standard library only).

Usage:
    python3 -m src.tasknote.cli add "Write the README"
    python3 -m src.tasknote.cli list
    python3 -m src.tasknote.cli done 1
    python3 -m src.tasknote.cli clear
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_STORE = Path("data/tasks.json")


def load_tasks(store: Path) -> list[dict]:
    if not store.exists():
        return []
    try:
        data = json.loads(store.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    return [t for t in data if isinstance(t, dict) and "title" in t]


def save_tasks(store: Path, tasks: list[dict]) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")


def add_task(store: Path, title: str) -> str:
    tasks = load_tasks(store)
    tasks.append({"title": title, "done": False})
    save_tasks(store, tasks)
    return f"추가했습니다: {title}"


def list_tasks(store: Path) -> str:
    tasks = load_tasks(store)
    if not tasks:
        return "할 일이 없습니다."
    lines = []
    for index, task in enumerate(tasks, start=1):
        mark = "x" if task.get("done") else " "
        lines.append(f"{index}. [{mark}] {task['title']}")
    return "\n".join(lines)


def mark_done(store: Path, number: int) -> str:
    tasks = load_tasks(store)
    if number < 1 or number > len(tasks):
        return f"{number}번 할 일이 없습니다."
    tasks[number - 1]["done"] = True
    save_tasks(store, tasks)
    return f"끝난 일로 표시했습니다: {tasks[number - 1]['title']}"


def clear_tasks(store: Path) -> str:
    save_tasks(store, [])
    return "할 일을 모두 지웠습니다."


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tasknote", description="할 일 메모 CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    p_add = sub.add_parser("add", help="할 일 추가")
    p_add.add_argument("title")
    sub.add_parser("list", help="할 일 목록")
    p_done = sub.add_parser("done", help="끝난 일로 표시")
    p_done.add_argument("number", type=int)
    sub.add_parser("clear", help="모두 지우기")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Path(getattr(args, "store", DEFAULT_STORE))
    if args.command == "add":
        print(add_task(store, args.title))
    elif args.command == "list":
        print(list_tasks(store))
    elif args.command == "done":
        print(mark_done(store, args.number))
    elif args.command == "clear":
        print(clear_tasks(store))
    return 0


if __name__ == "__main__":
    sys.exit(main())
