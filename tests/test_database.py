import unittest
import tempfile
import os
import sqlite3
from unittest.mock import patch

import database


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        db_path = os.path.join(
            self.temp_dir.name, "test.db"
        )

        self.patcher = patch.object(
            database, "DATABASE", db_path
        )
        self.patcher.start()

        database.init_db()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_create_url(self):
        record = database.create_url(
            "https://example.com", "abc123"
        )

        self.assertEqual(record["short_code"], "abc123")
        self.assertEqual(record["clicks"], 0)
        self.assertIsNotNone(record["created_at"])

    def test_get_url(self):
        database.create_url(
            "https://example.com", "abc123"
        )

        record = database.get_url("abc123")

        self.assertEqual(
            record["original_url"], "https://example.com"
        )

    def test_get_nonexistent_url(self):
        self.assertIsNone(database.get_url("missing"))

    def test_get_all_urls(self):
        database.create_url("https://example.com", "abc123")
        database.create_url("https://google.com", "xyz789")

        self.assertEqual(len(database.get_all_urls()), 2)

    def test_empty_database(self):
        self.assertEqual(database.get_all_urls(), [])

    def test_increment_clicks(self):
        database.create_url(
            "https://example.com", "abc123"
        )

        self.assertTrue(database.increment_clicks("abc123"))
        self.assertEqual(
            database.get_url("abc123")["clicks"], 1
        )

    def test_multiple_clicks(self):
        database.create_url(
            "https://example.com", "abc123"
        )

        for _ in range(5):
            database.increment_clicks("abc123")

        self.assertEqual(
            database.get_url("abc123")["clicks"], 5
        )

    def test_increment_nonexistent_url(self):
        self.assertFalse(
            database.increment_clicks("missing")
        )

    def test_delete_url(self):
        database.create_url(
            "https://example.com", "abc123"
        )

        self.assertTrue(database.delete_url("abc123"))
        self.assertIsNone(database.get_url("abc123"))

    def test_delete_nonexistent_url(self):
        self.assertFalse(database.delete_url("missing"))

    def test_duplicate_short_code(self):
        database.create_url(
            "https://example.com", "abc123"
        )

        with self.assertRaises(sqlite3.IntegrityError):
            database.create_url(
                "https://google.com", "abc123"
            )

    def test_database_initialization_idempotent(self):
        database.create_url(
            "https://example.com", "abc123"
        )

        database.init_db()

        self.assertEqual(len(database.get_all_urls()), 1)


if __name__ == "__main__":
    unittest.main()