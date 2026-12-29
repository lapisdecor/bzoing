"""
test_bzoing
----------------------------------
Tests for `bzoing` module.
"""

import datetime
import pickle
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import call, patch

from bzoing.tasks import Bzoinq, Monitor, Task


class TestTasksAndMonitor(unittest.TestCase):

    def test_creating_task(self):
        a = Bzoinq()
        a.create_task()
        self.assertTrue(len(a.task_list) == 1)

    def test_delete_task(self):
        a = Bzoinq()
        a.create_task()
        the_id = a.task_list[0].id
        a.remove_task(the_id)
        self.assertTrue(len(a.task_list) == 0)

    def test_monitor(self):
        a = Bzoinq()
        b = Monitor(a)
        b.start()
        self.addCleanup(b.stop)
        first_time = datetime.datetime.now() + datetime.timedelta(seconds=10)
        a.create_task("My test task", alarm=first_time, sound=False, notify=False)
        # sleep a bit to see if alarm works
        time.sleep(15)
        # check the if task was removed from task list
        self.assertTrue(len(a.task_list) == 0)


class TestMissedReminders(unittest.TestCase):
    def load_tasks(self, tasks):
        with tempfile.TemporaryDirectory() as directory:
            with (Path(directory) / "outfile.p").open("wb") as saved:
                pickle.dump(tasks, saved)
            with patch("bzoing.tasks.share_dir", directory):
                return Bzoinq()

    def test_notifies_for_overdue_tasks_with_notifications_enabled(self):
        now = datetime.datetime.now()
        past = now - datetime.timedelta(minutes=30)
        future = now + datetime.timedelta(minutes=30)
        reminders = self.load_tasks([
            Task(1, "--Call the vet", past, True, None, True),
            Task(2, "Quiet task", past, True, None, False),
            Task(3, "Future task", future, True, None, True),
            Task(4, "Water plants", past, False, None, True),
        ])

        with patch("bzoing.tasks.subprocess.Popen") as notify, patch("bzoing.tasks.Playme") as play:
            reminders.notify_missed_tasks()

        command = ["notify-send", "-a", "Bzoing", "-h", "boolean:suppress-sound:true", "--"]
        self.assertEqual(notify.call_args_list, [
            call([*command, "--Call the vet", "Missed reminder"]),
            call([*command, "Water plants", "Missed reminder"]),
        ])
        play.assert_not_called()
        self.assertEqual([task.id for task in reminders.get_due_tasks()], [1, 2, 4])
        self.assertEqual([task.id for task in reminders.get_task_list()], [3])

    def test_no_notifications_for_an_empty_past_task_list(self):
        reminders = self.load_tasks([])
        with patch("bzoing.tasks.subprocess.Popen") as notify:
            reminders.notify_missed_tasks()
        notify.assert_not_called()

    def test_missing_notify_send_keeps_past_tasks(self):
        past = datetime.datetime.now() - datetime.timedelta(minutes=30)
        reminders = self.load_tasks([Task(1, "Past task", past, True, None, True)])
        with patch("bzoing.tasks.subprocess.Popen", side_effect=FileNotFoundError("notify-send")):
            reminders.notify_missed_tasks()
        self.assertEqual([task.id for task in reminders.get_due_tasks()], [1])


if __name__ == '__main__':
    unittest.main()
