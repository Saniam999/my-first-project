import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from store import Store

class StoreTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.store = Store(self.db_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_category(self):
        cid = self.store.add_category("شخصی")
        self.assertGreater(cid, 0)

    def test_add_and_list_task(self):
        tid = self.store.add_task("تماس با علی")
        tasks = self.store.list_tasks()
        self.assertEqual(tasks[0]["id"], tid)
        self.assertEqual(tasks[0]["title"], "تماس با علی")

    def test_complete_task(self):
        tid = self.store.add_task("خرید")
        self.assertTrue(self.store.complete_task(tid))
        self.assertFalse(self.store.complete_task(tid))
        self.assertEqual(
            self.store.list_tasks("done")[0]["id"], tid
        )

    def test_delete_task(self):
        tid = self.store.add_task("کار آزمایشی")
        self.assertTrue(self.store.delete_task(tid))
        self.assertFalse(self.store.delete_task(tid))

    def test_daily_check(self):
        tid = self.store.add_daily_template("آب خوردن")
        self.store.set_daily_check(tid, "2026-12-29", True)
        result = self.store.daily_status("2026-12-29")
        self.assertEqual(result[0]["is_done"], 1)

    def test_daily_unchecked(self):
        tid = self.store.add_daily_template("مطالعه")
        result = self.store.daily_status("2026-12-29")
        self.assertEqual(result[0]["is_done"], 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
