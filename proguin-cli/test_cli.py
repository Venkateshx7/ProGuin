import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO

from cli import list_tasks


class TaskListingTests(unittest.TestCase):
    def listing(self, omit=None, **changes):
        task = {
            "name": "Read",
            "completed": False,
            "reward": None,
            "timer_minutes": 30,
            "scheduled_start": "2026-12-31 23:45",
            "started_at": None,
            "ends_at": None,
        }
        task.update(changes)
        if omit:
            del task[omit]
        original = deepcopy(task)
        output = StringIO()
        with redirect_stdout(output):
            list_tasks({"title": "Today", "tasks": [task]})
        self.assertEqual(task, original)
        return output.getvalue()

    def test_preview_crosses_midnight(self):
        self.assertIn("(Ends (Scheduled): 2027-01-01 00:15)", self.listing())

    def test_real_end_takes_priority(self):
        text = self.listing(
            started_at="2026-12-31T23:55:00", ends_at="2027-01-01T00:25:00"
        )
        self.assertIn("(Ends: 2027-01-01T00:25:00)", text)
        self.assertEqual(text.count("Ends"), 1)

    def test_no_preview_without_a_valid_schedule_and_timer(self):
        for changes in (
            {"omit": "timer_minutes"},
            {"omit": "scheduled_start"},
            {"timer_minutes": None},
            {"scheduled_start": None},
            {"scheduled_start": "2026-02-30 09:00"},
            {"scheduled_start": "9999-12-31 23:45"},
        ):
            with self.subTest(changes=changes):
                self.assertNotIn("Ends", self.listing(**changes))

    def test_zero_minute_timer_is_still_a_timer(self):
        text = self.listing(timer_minutes=0)
        self.assertIn("(Ends (Scheduled): 2026-12-31 23:45)", text)
