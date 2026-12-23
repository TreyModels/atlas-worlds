"""Lightweight checks for scheduling and stopping without running R."""
import subprocess
import sys
import unittest
from datetime import timedelta
from overnight import START, END, allowed, capacity, stop_child


class OvernightTests(unittest.TestCase):
    def test_window(self):
        self.assertFalse(allowed(START - timedelta(seconds=1)))
        self.assertTrue(allowed(START))
        self.assertTrue(allowed(END - timedelta(seconds=1)))
        self.assertFalse(allowed(END))

    def test_resource_guard(self):
        self.assertFalse(capacity(None, 0, 0))
        self.assertFalse(capacity(27, 0, 0))
        self.assertFalse(capacity(90, 4, 0))
        self.assertFalse(capacity(40, 1, 1))
        self.assertTrue(capacity(28, 1, 0))
        self.assertTrue(capacity(45, 1, 1))

    def test_stop_own_fake_child(self):
        proc = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'],
                                start_new_session=True)
        try:
            stop_child(proc)
            self.assertIsNotNone(proc.poll())
        finally:
            if proc.poll() is None:
                stop_child(proc)


if __name__ == '__main__':
    unittest.main()
