"""Library ordering settings and successful-opening history across restarts."""
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from test_platepilot import pp, FakePage, box_stl, write_tree


class LibrarySort(unittest.TestCase):
    def setUp(self):
        self.storage = tempfile.TemporaryDirectory()
        self.models = tempfile.TemporaryDirectory()
        self.addCleanup(self.storage.cleanup)
        self.addCleanup(self.models.cleanup)
        self.root = os.path.realpath(self.models.name)
        self.part2 = os.path.join(self.root, 'Part 2')
        self.part10 = os.path.join(self.root, 'Part 10')
        write_tree(self.root, {'Part 2/p.stl': box_stl(5, 6, 7), 'Part 10/p.stl': box_stl(2, 3, 4), 'bad.zip': b'not a zip'})
        self.page = self.restart()

    def restart(self, config_text=None):
        page = FakePage(self.storage.name)
        page.config_text = config_text or json.dumps({'folders': [self.root]})
        page.send({'type': 'scan'})
        return page

    @staticmethod
    def rows(page):
        return next(m['archives'] for m in reversed(page.messages) if m.get('type') == 'archives')

    def opened(self, path, stamp):
        with patch.object(pp.time, 'time', return_value=stamp):
            self.page.send({'type': 'open_model', 'path': path, 'kind': 'folder'})

    def test_sort_choice_is_saved_and_restored_with_existing_settings(self):
        self.assertEqual(self.page._config()['library_sort'], 'newest')
        for choice in ('name', 'recent', 'newest'):
            self.page.send({'type': 'save_settings', 'config': {'library_sort': choice}})
            restarted = self.restart(self.page.config_text)
            self.assertEqual(restarted._config()['library_sort'], choice)
            self.assertEqual(restarted._config()['folders'], [self.root])
        self.page.send({'type': 'save_settings', 'config': {'library_sort': 'name'}})
        self.page.send({'type': 'save_settings', 'config': {'theme': 'night'}})
        self.assertEqual(self.page._config()['library_sort'], 'name')

    def test_invalid_and_older_settings_fall_back_to_newest(self):
        for value in (None, '', 'elsewhere', ['name'], {}):
            self.page.config_text = json.dumps({'library_sort': value})
            self.assertEqual(self.page._config()['library_sort'], 'newest')
        self.page.send({'type': 'save_settings', 'config': {'library_sort': 'bad'}})
        self.assertEqual(self.page._config()['library_sort'], 'newest')

    def test_open_history_survives_restart_and_rescan(self):
        self.assertTrue(all(r['last_opened'] == 0 for r in self.rows(self.page)))
        self.opened(self.part2, 100)
        self.opened(self.part10, 200)
        self.opened(self.part2, 300)
        restarted = self.restart()
        history = {r['path']: r['last_opened'] for r in self.rows(restarted)}
        self.assertEqual(history[self.part2], 300)
        self.assertEqual(history[self.part10], 200)

    def test_scan_star_and_mark_all_seen_do_not_record_opening(self):
        self.page.send({'type': 'set_favorite', 'path': self.part2, 'favorite': True})
        self.page.send({'type': 'mark_seen'})
        self.page.send({'type': 'scan'})
        self.assertTrue(all(r['last_opened'] == 0 for r in self.rows(self.page)))
        self.opened(self.part2, 100)
        self.page.send({'type': 'scan'})
        self.page.send({'type': 'set_favorite', 'path': self.part2, 'favorite': False})
        self.assertEqual(next(r['last_opened'] for r in self.rows(self.page) if r['path'] == self.part2), 100)

    def test_failed_open_does_not_record_history(self):
        self.page.on_message({'type': 'open_model', 'path': os.path.join(self.root, 'bad.zip'), 'kind': 'zip'})
        self.assertEqual(self.page.messages[-1]['type'], 'error')
        self.assertFalse(self.page._library().get('last_opened'))

    def test_automatic_import_preview_does_not_count_as_an_explicit_open(self):
        self.page._open_source(self.page._config(), self.part2, 'folder', mark_seen=False)
        self.assertFalse(self.page._library().get('last_opened'))
        self.assertEqual(next(r['last_opened'] for r in self.rows(self.page) if r['path'] == self.part2), 0)

    def test_invalid_history_does_not_break_library(self):
        for history in ([], {'irrelevant': 9}, {pp._folder_key(self.part2): 'bad'},
                        {pp._folder_key(self.part2): float('inf')}, {pp._folder_key(self.part2): -1}):
            self.page._library()['last_opened'] = history
            self.page.send({'type': 'scan'})
            self.assertTrue(all(r['last_opened'] == 0 for r in self.rows(self.page)))
        self.page._library()['last_opened'] = []
        self.opened(self.part2, 150)
        self.assertEqual(next(r['last_opened'] for r in self.rows(self.page) if r['path'] == self.part2), 150)
