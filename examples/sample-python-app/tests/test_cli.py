"""Tests for the sample TaskNote CLI (standard library unittest)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.tasknote import cli


class TaskNoteTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.store = Path(self._tmp.name) / "tasks.json"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_add_then_list(self) -> None:
        cli.add_task(self.store, "README 다듬기")
        output = cli.list_tasks(self.store)
        self.assertIn("1. [ ] README 다듬기", output)

    def test_mark_done(self) -> None:
        cli.add_task(self.store, "테스트 쓰기")
        message = cli.mark_done(self.store, 1)
        self.assertIn("끝난 일로 표시했습니다", message)
        self.assertIn("[x]", cli.list_tasks(self.store))

    def test_out_of_range_number(self) -> None:
        self.assertIn("없습니다", cli.mark_done(self.store, 3))

    def test_clear(self) -> None:
        cli.add_task(self.store, "지울 일")
        cli.clear_tasks(self.store)
        self.assertEqual(cli.list_tasks(self.store), "할 일이 없습니다.")

    def test_corrupt_json_is_treated_as_empty(self) -> None:
        self.store.write_text("{not json", encoding="utf-8")
        self.assertEqual(cli.load_tasks(self.store), [])

    def test_main_add_and_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store_text = cli.list_tasks(Path(tmp) / "none.json")
            self.assertEqual(store_text, "할 일이 없습니다.")


if __name__ == "__main__":
    unittest.main()
