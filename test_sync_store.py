import os
import tempfile
import unittest

from commands.sync import add_synced_category, category_ids_for_guild, load_sync_data, save_sync_data


class SyncStoreTests(unittest.TestCase):
    def test_missing_file_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "sync.json")

            self.assertEqual(load_sync_data(path), {})
            self.assertTrue(os.path.exists(path))

    def test_category_is_stored_under_its_server(self):
        data = {}

        self.assertTrue(add_synced_category(data, 10, 301))
        self.assertFalse(add_synced_category(data, 10, "301"))
        self.assertTrue(add_synced_category(data, 10, 302))
        self.assertTrue(add_synced_category(data, 99, 301))

        self.assertEqual(category_ids_for_guild(data, 10), [301, 302])
        self.assertEqual(category_ids_for_guild(data, "99"), [301])

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "sync.json")
            save_sync_data(data, path)
            self.assertEqual(category_ids_for_guild(load_sync_data(path), 10), [301, 302])


if __name__ == "__main__":
    unittest.main()
