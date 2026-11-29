import tempfile
import unittest
from pathlib import Path

from manager import FileManager, FileManagerError


class FileManagerTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.fm = FileManager(str(self.root))

    def tearDown(self):
        self._tmp.cleanup()

    def test_make_and_remove_dir(self):
        self.fm.make_dir("docs")
        self.assertTrue((self.root / "docs").is_dir())
        self.fm.remove_dir("docs")
        self.assertFalse((self.root / "docs").exists())

    def test_escape_blocked(self):
        with self.assertRaises(FileManagerError):
            self.fm.make_dir("../evil")

    def test_escape_via_enter_blocked(self):
        with self.assertRaises(FileManagerError):
            self.fm.enter("..")

    def test_enter_and_back(self):
        self.fm.make_dir("a")
        self.fm.enter("a")
        self.assertEqual(self.fm.current_path(), "/a")
        self.fm.back()
        self.assertEqual(self.fm.current_path(), "/")

    def test_write_read_delete_file(self):
        self.fm.make_file("hello.txt")
        self.fm.write_file("hello.txt", "Привет, мир!")
        self.assertEqual(self.fm.read_file("hello.txt"), "Привет, мир!")
        self.fm.delete_file("hello.txt")
        with self.assertRaises(FileManagerError):
            self.fm.read_file("hello.txt")

    def test_copy_move_rename(self):
        self.fm.make_dir("inbox")
        self.fm.make_dir("outbox")
        self.fm.enter("inbox")
        self.fm.write_file("a.txt", "data")
        self.fm.copy_file("a.txt", "../outbox")
        self.assertTrue((self.root / "outbox" / "a.txt").is_file())

        self.fm.make_file("b.txt")
        self.fm.move_file("b.txt", "../outbox")
        self.assertFalse((self.root / "inbox" / "b.txt").exists())
        self.assertTrue((self.root / "outbox" / "b.txt").is_file())

        self.fm.rename_file("a.txt", "c.txt")
        self.assertTrue((self.root / "inbox" / "c.txt").is_file())


if __name__ == "__main__":
    unittest.main()