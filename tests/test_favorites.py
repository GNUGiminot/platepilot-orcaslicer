"""Favorites survive restarts and refreshes without changing source visibility."""
import json
import os
import tempfile
import unittest

from test_platepilot import pp, FakePage, box_stl, write_tree


class Favorites(unittest.TestCase):
    def setUp(self):
        self.storage = tempfile.TemporaryDirectory()
        self.models = tempfile.TemporaryDirectory()
        self.addCleanup(self.storage.cleanup)
        self.addCleanup(self.models.cleanup)
        self.root = os.path.realpath(self.models.name)
        self.path = os.path.join(self.root, 'bracket')
        write_tree(self.root, {'bracket/part.stl': box_stl(5, 6, 7), 'other/part.stl': box_stl(2, 3, 4)})
        self.page = self.restart()

    def restart(self):
        page = FakePage(self.storage.name)
        page.config_text = json.dumps({'folders': [self.root]})
        page.send({'type': 'scan'})
        return page

    def rows(self, page=None):
        return next(m['archives'] for m in reversed((page or self.page).messages) if m.get('type') == 'archives')

    def test_star_survives_restart_and_changed_source(self):
        self.page.send({'type': 'set_favorite', 'path': self.path, 'favorite': True})
        self.assertEqual([r['path'] for r in self.rows() if r['favorite']], [self.path])
        self.assertFalse(any(m.get('type') == 'archive' for m in self.page.messages))
        write_tree(self.root, {'bracket/part.stl': box_stl(8, 9, 10)})
        restarted = self.restart()
        self.assertEqual([r['path'] for r in self.rows(restarted) if r['favorite']], [self.path])
        self.assertEqual(len(self.rows(restarted)), 2)

    def test_removal_is_saved_and_repeated_requests_are_idempotent(self):
        for value in (True, True, False, False):
            self.page.send({'type': 'set_favorite', 'path': self.path, 'favorite': value})
            self.assertEqual(next(r['favorite'] for r in self.rows() if r['path'] == self.path), value)
        self.assertFalse(any(r['favorite'] for r in self.rows(self.restart())))

    def test_unknown_source_cannot_add_arbitrary_paths(self):
        with self.assertRaises(AssertionError):
            self.page.send({'type': 'set_favorite', 'path': os.path.join(self.root, 'absent'), 'favorite': True})
        self.assertFalse(self.page._library().get('favorites'))

    def test_star_does_not_override_hidden_or_type_filters(self):
        self.page.send({'type': 'set_favorite', 'path': self.path, 'favorite': True})
        self.page.send({'type': 'hide_source', 'path': self.path})
        self.assertNotIn(self.path, [r['path'] for r in self.rows()])
        self.assertTrue(self.page._library()['favorites'][pp._folder_key(self.path)])
        self.page.config_text = json.dumps({'folders': [self.root], 'model_types': ['step']})
        self.page.send({'type': 'scan'})
        self.assertEqual(self.rows(), [])

    def test_temporarily_removed_watch_folder_keeps_favorites(self):
        self.page.send({'type': 'set_favorite', 'path': self.path, 'favorite': True})
        self.page.send({'type': 'remove_folder', 'path': self.root})
        self.assertEqual(self.rows(), [])
        self.assertTrue(any(r['favorite'] for r in self.rows(self.restart())))

    def test_old_library_without_favorites_and_malformed_favorites_still_scan(self):
        self.assertTrue(all(r['favorite'] is False for r in self.rows()))
        self.page._library()['favorites'] = []
        self.page.send({'type': 'scan'})
        self.assertTrue(all(r['favorite'] is False for r in self.rows()))
        self.page.send({'type': 'set_favorite', 'path': self.path, 'favorite': True})
        self.assertTrue(any(r['favorite'] for r in self.rows()))
