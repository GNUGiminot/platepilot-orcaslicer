"""Local library features: persistent categories, index correctness, thumbnails and mesh formats."""
import base64
import io
import json
import os
import struct
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from test_platepilot import pp, FakePage, box_stl, write_tree


OBJ = b'v 0 0 0\nv 5 0 0\nv 5 4 0\nv 0 4 2\nf 1 2 3\nf -4 -2 -1\n'
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')


class LibraryTools(unittest.TestCase):
    def setUp(self):
        self.store = tempfile.TemporaryDirectory()
        self.files = tempfile.TemporaryDirectory()
        self.addCleanup(self.store.cleanup)
        self.addCleanup(self.files.cleanup)
        self.root = os.path.realpath(self.files.name)
        self.path = os.path.join(self.root, 'bracket')
        write_tree(self.root, {'bracket/a.stl': box_stl(5, 6, 7), 'bracket/b.stl': box_stl(3, 4, 5)})
        self.page = self.restart()

    def restart(self):
        page = FakePage(self.store.name)
        page.config_text = json.dumps({'folders': [self.root]})
        page.send({'type': 'scan'})
        return page

    def message(self, page=None):
        return next(m for m in reversed((page or self.page).messages) if m.get('type') == 'archives')

    def action(self, action, **data):
        self.page.send({'type': 'category', 'action': action, **data})

    def create(self, name):
        self.action('create', name=name)
        return next(c['id'] for c in self.message()['categories'] if c['name'] == name)

    def test_categories_assign_multiple_rename_and_survive_restart(self):
        a, b = self.create('Printer'), self.create('House')
        with open(os.path.join(self.path, 'a.stl'), 'rb') as stream:
            before = stream.read()
        self.action('assign', path=self.path, categories=[a, b, a])
        self.action('rename', id=a, name='For printer')
        restarted = self.restart()
        self.assertEqual(self.message(restarted)['archives'][0]['categories'], [a, b])
        self.assertEqual({c['name'] for c in self.message(restarted)['categories']}, {'For printer', 'House'})
        self.assertEqual({c['count'] for c in self.message(restarted)['categories']}, {1})
        with open(os.path.join(self.path, 'a.stl'), 'rb') as stream:
            self.assertEqual(stream.read(), before)
        self.assertFalse(any(m.get('type') == 'archive' for m in self.page.messages))

    def test_delete_category_only_removes_that_label(self):
        a,b = self.create('One'),self.create('Two')
        self.action('assign',path=self.path,categories=[a,b])
        self.action('delete',id=a)
        self.assertEqual(self.message()['archives'][0]['categories'],[b])
        self.assertTrue(os.path.isfile(os.path.join(self.path,'a.stl')))
        self.assertEqual(self.message()['categories'][0]['count'],1)

    def test_category_names_validate_without_losing_existing_data(self):
        self.create('Printer')
        for name in ('', ' ', 'x'*61, 'printer', 'bad\nname'):
            self.page.on_message({'type':'category','action':'create','name':name})
            self.assertEqual(self.page.messages[-1]['type'],'error')
        self.assertEqual(len(self.page._categories()[0]),1)

    def test_forged_assignment_cannot_touch_unknown_sources_or_categories(self):
        for values in ({'path':'C:\\Windows','categories':[]},{'path':self.path,'categories':['unknown']}):
            self.page.on_message({'type':'category','action':'assign',**values})
            self.assertEqual(self.page.messages[-1]['type'],'error')
        self.assertFalse(self.page._categories()[1])

    def test_category_stays_after_content_changes_and_folder_readd(self):
        cat=self.create('Keep')
        self.action('assign',path=self.path,categories=[cat])
        write_tree(self.root,{'bracket/a.stl':box_stl(10,11,12)})
        self.page.send({'type':'remove_folder','path':self.root})
        self.assertEqual(self.message()['archives'],[])
        self.assertEqual(self.message(self.restart())['archives'][0]['categories'],[cat])

    def test_refresh_walks_once_and_detects_file_changes(self):
        write_tree(self.root, {"CH340_drivers-example/deep/no.stl": box_stl(5, 6, 7)})
        with patch.object(pp.os, "walk", wraps=os.walk) as walk:
            first, _, _ = pp._scan_folder(self.root)
        self.assertEqual(walk.call_count, 1)
        self.assertEqual([row["name"] for row in first], ["bracket"])
        write_tree(self.root, {"bracket/a.stl": box_stl(10, 11, 12), "new.stl": box_stl(1, 2, 3)})
        changed, _, _ = pp._scan_folder(self.root, split_root=True)
        self.assertNotEqual(first[0]["fingerprint"], next(row["fingerprint"] for row in changed if row["name"] == "bracket"))
        self.assertIn("new.stl", [row["name"] for row in changed])
        os.remove(os.path.join(self.root, "new.stl"))
        changed, _, _ = pp._scan_folder(self.root, split_root=True)
        self.assertNotIn("new.stl", [row["name"] for row in changed])

    def test_denial_is_retried_only_on_full_refresh(self):
        with patch.object(pp, "_scan_folder", side_effect=PermissionError("declined")) as scan:
            self.page.send({"type": "scan"})
            self.page.send({"type": "scan"})
            scan.assert_called_once()
            self.assertEqual(self.message()["archives"], [])
        self.page.send({"type": "scan", "full": True})
        self.assertEqual(len(self.message()["archives"]), 1)

    def test_thumbnail_archive_and_folder_share_copy_permission_targets(self):
        write_tree(self.root, {"bracket/no.txt": b"not a model", "other/keep.stl": box_stl(1, 2, 3)})
        archive = os.path.join(self.root, "bracket", "bundle.zip")
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr("a.stl", box_stl(2, 4, 6))
        self.page.send({"type": "scan"})
        with patch.object(pp.shutil, "copytree", wraps=pp.shutil.copytree) as copy:
            self.page.send({"type": "thumbnail_source", "path": archive, "manual": True})
            self.assertTrue(self.page.messages[-1]["uri"])
            self.page.send({"type": "open_model", "path": archive, "kind": "zip"})
            self.page.send({"type": "open_model", "path": self.path, "kind": "folder"})
        root_calls = [call.args[:2] for call in copy.call_args_list if call.args[0] == self.root]
        self.assertEqual(len(root_calls), 2)  # Opening the ZIP reused the thumbnail snapshot.
        self.assertEqual(root_calls[0], root_calls[1])
        copied = self.page._selected_source[0]
        self.assertEqual(set(os.listdir(copied)), {"manifest.json", "a.stl", "b.stl"})
        self.assertTrue(os.path.isfile(os.path.join(self.path, "no.txt")))

    def test_native_part_restores_original_path_when_reloaded(self):
        path = os.path.join(self.path, "native.step")
        write_tree(self.path, {"native.step": b"step"})
        self.page.send({"type": "scan"})
        self.page.send({"type": "open_model", "path": self.path, "kind": "folder"})
        part = next(p for p in self.page._current_parts(self.page._config()) if p["filetype"] == "step")
        self.assertTrue(part["open_in_orca"])
        self.assertEqual(part["member"], path)

    def test_old_checkbox_without_recursive_grant_uses_one_grouped_scan_and_copy(self):
        config = self.page._config()
        config["tree_read_roots"] = [self.root]  # 0.11.2 setting survives a host reinstall.
        self.page.config_text = json.dumps(config)
        write_tree(self.root, {"archive/deep/no.txt": b"not a model", "other/keep.stl": box_stl(1, 2, 3)})
        with patch.object(pp.os, "walk", wraps=os.walk) as walk:
            self.page.send({"type": "scan", "full": True})
            walk.assert_called_once()
            self.assertEqual(walk.call_args.args[0], self.root)
        with patch.object(pp.shutil, "copytree", wraps=pp.shutil.copytree) as copy:
            self.page.send({"type": "thumbnail_source", "path": self.path, "key": "cover", "manual": True})
            self.assertTrue(self.page.messages[-1]["uri"])
            self.page.send({"type": "open_model", "path": self.path, "kind": "folder"})
        root_calls = [c.args for c in copy.call_args_list if c.args and c.args[0] == self.root]
        self.assertEqual(len(root_calls), 2)
        self.assertEqual(root_calls[0][:2], root_calls[1][:2])
        self.assertNotIn("tree_read_roots", self.page._config())

    def test_index_reuses_listings_with_no_recursive_grant_and_groups_rebuild(self):
        with patch.object(pp.os, "scandir", wraps=os.scandir) as scan:
            self.page.send({"type": "scan"})
            scan.assert_not_called()
        original = self.message()["archives"][0]["fingerprint"]
        write_tree(self.root, {"bracket/a.stl": box_stl(10, 11, 12), "added/deep/new.stl": box_stl(2, 3, 4)})
        # A rebuild may descend, but only through the single standard-library walk.
        with patch.object(pp.os, "walk", wraps=os.walk) as walk:
            self.page.send({"type": "scan"})
            walk.assert_called_once()
            self.assertEqual(walk.call_args.args[0], self.root)
        after = self.message()["archives"]
        self.assertTrue(any("deep" in row["name"] for row in after))
        self.assertNotEqual(original, next(row["fingerprint"] for row in after if row["name"] == "bracket"))
        with patch.object(pp.os, "walk", wraps=os.walk) as walk:
            self.page.send({"type": "scan", "full": True})
            walk.assert_called_once()

    def test_declining_thumbnail_access_only_prompts_once_per_root_until_retry(self):
        request = {"type": "thumbnail_source", "path": self.path, "key": "cover", "manual": True}
        with patch.object(pp.shutil, "copytree", side_effect=PermissionError("declined")) as copy:
            self.page.send(request)
            self.assertEqual(self.page.messages[-1]["error"], pp._t("err.folder_copy_permission"))
            self.page.send(request)
            self.assertEqual(self.page.messages[-1]["error"], pp._t("err.folder_copy_permission"))
            copy.assert_called_once()
        self.page.send({"type": "scan", "full": True})
        self.page.send(request)
        self.assertTrue(self.page.messages[-1]["uri"])

    def test_broken_zip_thumbnail_is_reported_then_the_next_source_still_loads(self):
        path = os.path.join(self.root, "broken.zip")
        write_tree(self.root, {"broken.zip": b"not a zip"})
        self.page.send({"type": "scan"})
        self.page.send({"type": "thumbnail_source", "path": path, "key": "invalid", "manual": True})
        self.assertEqual(self.page.messages[-1]["key"], "invalid")
        self.assertIn("error", self.page.messages[-1])
        self.assertFalse(self.page.messages[-1]["uri"])
        self.page.send({"type": "thumbnail_source", "path": self.path, "key": "next", "manual": True})
        self.assertTrue(self.page.messages[-1]["uri"])
        self.assertNotIn("error", self.page.messages[-1])

    def test_thumbnails_can_be_disabled_without_touching_model_or_cache(self):
        cfg = self.page._config()
        cfg["thumbnails_enabled"] = False
        self.page.send({"type": "save_settings", "config": cfg})
        self.assertFalse(self.page._config()["thumbnails_enabled"])
        with patch.object(pp.shutil, "copytree", side_effect=AssertionError("thumbnail should not read")):
            self.page.send({"type": "thumbnail_source", "path": self.path, "key": "off", "manual": True})
        self.assertEqual(self.page.messages[-1]["key"], "off")
        self.assertEqual(self.page.messages[-1]["uri"], "")

    def test_bulk_does_not_prompt_for_a_separate_nested_permission(self):
        chosen = (self.path, (), os.path.join(self.store.name, "sid"))
        with patch.object(pp, "_short_copy_location", return_value=chosen), patch.object(pp.shutil, "copytree") as copy:
            self.page.send({"type": "thumbnail_source", "path": self.path, "key": "deep",
                            "manual": True, "bulk": True})
            copy.assert_not_called()
        self.assertEqual(self.page.messages[-1]["error"], pp._t("err.thumbnail_failed", error=pp._t("err.snapshot_deep_bulk")))

    def test_automatic_cover_only_reads_after_grouped_copy_has_succeeded(self):
        request = {"type": "thumbnail_source", "path": self.path, "key": "background"}
        self.page.send(request)
        self.assertFalse(self.page.messages[-1]["uri"])
        self.page.send(dict(request, manual=True, bulk=True))
        self.assertTrue(self.page.messages[-1]["uri"])
        write_tree(self.root, {"other/c.stl": box_stl(3, 5, 6)})
        self.page.send({"type": "scan"})
        self.page.send(dict(request, path=os.path.join(self.root, "other")))
        self.assertTrue(self.page.messages[-1]["uri"])

    def test_dense_thumbnail_simplifies_the_entire_mesh(self):
        model = box_stl(10, 20, 6)
        count = struct.unpack_from("<I", model, 80)[0]
        dense = model[:80] + struct.pack("<I", count * 500) + model[84:] * 500
        with patch.object(pp, "_sample_triangles", side_effect=AssertionError("must not sample")):
            uri = pp._thumbnail_svg(dense)
        svg = base64.b64decode(uri.split(",", 1)[1]).decode("utf-8")
        self.assertEqual(svg.count("<polygon"), count)
        self.assertIn('viewBox="0 0 160 120"', svg)

    @unittest.skipUnless(os.name == "nt", "Win32 path length contract")
    def test_long_staging_path_uses_one_closer_ancestor(self):
        folder = os.path.join(self.root, "branch-" + "x" * 50, "model-" + "y" * 40)
        name = "part-" + "z" * 30 + ".stl"
        cache = os.path.join(self.store.name, "cache-" + "w" * 60)
        source, relative, staging = pp._short_copy_location(self.root, folder, [name], cache)
        self.assertTrue(pp._safe_archive_path(source, self.root))
        self.assertNotEqual(source, self.root)
        self.assertLess(pp._win_path_units(os.path.join(staging, *relative, name)), 260)

    @unittest.skipUnless(os.name == "nt", "Win32 path length contract")
    def test_long_archive_keeps_its_original_source_and_gets_a_short_cache_name(self):
        long_name = "Printable assembly and long model name " * 3 + ".zip"
        origin = os.path.join(self.root, long_name)
        with zipfile.ZipFile(origin, "w") as archive:
            archive.writestr("a.stl", box_stl(2, 4, 6))
        store = os.path.join(self.store.name, "cloud-cache-" + "c" * 75)
        os.makedirs(store)
        page = FakePage(store)
        page.config_text = json.dumps({"folders": [self.root]})
        page.send({"type": "scan"})
        page.send({"type": "thumbnail_source", "path": origin, "key": "long", "manual": True})
        self.assertTrue(page.messages[-1]["uri"])
        page.send({"type": "open_model", "path": origin, "kind": "zip"})
        self.assertEqual(page._selected_path, origin)
        self.assertEqual(page._open_parts[0]["name"], "a.stl")
        self.assertTrue(os.path.basename(page._selected_source[0]).startswith("model-"))
        self.assertTrue(os.path.exists(origin))

    @unittest.skipUnless(os.name == "nt", "Win32 path length contract")
    def test_long_loose_name_survives_reload_and_basket(self):
        long_name = "Long model original name " * 5 + ".stl"
        store = os.path.join(self.store.name, "cloud-cache-" + "c" * 75)
        os.makedirs(store)
        page = FakePage(store)
        page.config_text = json.dumps({"folders": [self.root]})
        write_tree(self.root, {long_name: box_stl(5, 6, 7)})
        original = os.path.join(self.root, long_name)
        page.send({"type": "scan"})
        with patch.object(pp.shutil, "copyfile", wraps=pp.shutil.copyfile) as copy:
            page.send({"type": "open_model", "path": original, "kind": "file"})
            member = page._open_parts[0]["member"]
            parts = page._current_parts(page._config())
            self.assertEqual(parts[0]["name"], long_name)
            self.assertEqual(parts[0]["member"], member)
            self.assertNotEqual(os.path.basename(member), long_name)
            page.send({"type": "basket_add", "members": [member]})
            basket = page._basket_entries()[0]
            blobs = page._read_basket_blobs([f"basket:{basket['id']}:1"])
            self.assertEqual(len(blobs), 1)
            page.send({"type": "open_model", "path": original, "kind": "file"})
            copy.assert_called_once()
        self.assertTrue(os.path.isfile(original))

    def test_source_scan_skips_cloud_only_files_without_opening_them(self):
        with patch.object(pp,'_cloud_only',side_effect=lambda path,stat=None:path.endswith('a.stl')):
            rows,_,_=pp._scan_folder(self.root)
        self.assertEqual(rows[0]['files'],['b.stl'])
        from types import SimpleNamespace
        self.assertTrue(pp._cloud_only('unused',SimpleNamespace(st_file_attributes=0x1000)))
        self.assertFalse(pp._cloud_only('unused',SimpleNamespace(st_file_attributes=0)))

    def test_thumbnail_keeps_selection_history_and_originals_unchanged(self):
        self.page.send({'type':'thumbnail_source','path':self.path,'key':'cover','manual':True})
        msg=self.page.messages[-1]
        self.assertEqual(msg['type'],'thumbnail')
        self.assertTrue(msg['uri'].startswith('data:image/svg+xml;base64,'))
        self.assertIsNone(getattr(self.page,'_selected_source',None))
        self.assertFalse(self.page._library().get('last_opened'))
        self.assertEqual(len(os.listdir(self.path)),2)

    def test_part_thumbnail_cache_reuses_geometry_render(self):
        self.page.send({'type':'open_model','path':self.path,'kind':'folder'})
        request={'type':'thumbnail_part','source':self.path,'index':0,'key':'part','token':1}
        self.page.send(request)
        uri=self.page.messages[-1]['uri']
        self.assertTrue(uri)
        with patch.object(pp,'_thumbnail_svg',side_effect=AssertionError('should use cache')):
            self.page.send(request)
        self.assertEqual(self.page.messages[-1]['uri'],uri)
        self.page.send(dict(request,source='missing'))
        self.assertEqual(self.page.messages[-1]['uri'],'')

    def test_embedded_thumbnail_uses_png_and_rejects_svg(self):
        def archive(name,content):
            out=io.BytesIO()
            with zipfile.ZipFile(out,'w') as z:z.writestr(name,content)
            return out.getvalue()
        uri=pp._embedded_thumbnail(archive('Metadata/thumbnail.png',PNG))
        self.assertEqual(base64.b64decode(uri.split(',')[1]),PNG)
        self.assertEqual(pp._embedded_thumbnail(archive('Metadata/thumbnail.svg',b'<svg onload="alert(1)"/>')),'')
        self.assertEqual(pp._embedded_thumbnail(b'bad'), '')

    def test_obj_preview_basket_and_geometry_conversion(self):
        write_tree(self.root,{'part.obj':OBJ})
        self.page.send({'type':'scan'})
        path=os.path.join(self.root,'part.obj')
        self.page.send({'type':'open_model','path':path,'kind':'file'})
        part=self.page._open_parts[0]
        self.assertEqual((part['filetype'],part['facets']),('obj',2))
        self.assertEqual(part['dims'],[5,4,2])
        self.page.send({'type':'basket_add','members':[part['member']]})
        self.assertEqual(self.page._basket_entries()[0]['dims'],[5,4,2])

    def test_obj_concave_polygon_preserves_area_and_negative_indices(self):
        raw=pp._obj_to_stl(b'v 0 0 0\nv 2 0 0\nv 2 2 0\nv 1 1 0\nv 0 2 0\nf -5 -4 -3 -2 -1\n')
        triangles,_=pp._sample_triangles(raw)
        area=sum(abs((t[3]-t[0])*(t[7]-t[1])-(t[4]-t[1])*(t[6]-t[0]))/2 for t in triangles)
        self.assertEqual((len(triangles),area),(3,3))
        for bad in (b'v nan 0 0\nf 1 1 1',b'v 1 2 3\nf 0 1 1',b'v 0 0 0\nf 1 2 3'):
            with self.assertRaises((ValueError,OverflowError)):pp._obj_to_stl(bad)

    def test_ply_ascii_and_binary(self):
        body=b'0 0 0\n3 0 0\n0 4 2\n3 0 1 2\n'
        header=b'ply\nformat ascii 1.0\nelement vertex 3\nproperty float x\nproperty float y\nproperty float z\nelement face 1\nproperty list uchar int vertex_indices\nend_header\n'
        for raw in (header+body,header.replace(b'ascii',b'binary_little_endian')+struct.pack('<9fB3i',0,0,0,3,0,0,0,4,2,3,0,1,2)):
            info=pp._binary_stl_info(pp._ply_to_stl(raw))
            self.assertEqual(info['dims'],[3,4,2])
            self.assertEqual(info['facets'],1)

    def test_show_in_folder_only_accepts_scanned_sources(self):
        with patch.object(pp,'_reveal_source') as reveal:
            self.page.send({'type':'reveal_source','path':self.path})
            reveal.assert_called_once_with(self.path)
            self.page.on_message({'type':'reveal_source','path':'C:\\Windows'})
            self.assertEqual(self.page.messages[-1]['type'],'error')
            self.assertEqual(reveal.call_count,1)

    def test_new_formats_are_indexed_and_amf_is_delegated(self):
        write_tree(self.root,{'part.obj':OBJ,'shape.amf':b'<amf/>','scan.ply':b'ply'})
        self.page.send({'type':'scan'})
        rows=self.message()['archives']
        self.assertTrue({'part.obj','shape.amf','scan.ply'} <= {r['name'] for r in rows})
        parts=pp._read_loose_folder(self.root,self.root)
        amf=next(p for p in parts if p['filetype']=='amf')
        self.assertTrue(amf['open_in_orca'])
        self.assertFalse(amf['included'])

    def test_prepare_selection_uses_existing_export_path(self):
        self.page.send({'type':'open_model','path':self.path,'kind':'folder'})
        members=[p['member'] for p in self.page._open_parts]
        profile={'name':'QA','size':{'x':245,'y':245},'height':250}
        with patch.object(pp,'_get_profile',return_value=profile), patch.object(pp,'_project_settings',return_value='{}'), patch.object(pp,'_open_project') as opened:
            self.page.send({'type':'prepare_selection','included':members,'margin':4})
            opened.assert_called_once()
            output=opened.call_args.args[0]
        self.assertTrue(os.path.isfile(output))
        with zipfile.ZipFile(output) as archive:
            self.assertIsNone(archive.testzip())
        self.assertTrue(any(m.get('type')=='project_ready' and m.get('opened') for m in self.page.messages))

    def test_prepare_selection_refuses_parts_that_do_not_fit(self):
        self.page.send({'type':'open_model','path':self.path,'kind':'folder'})
        profile={'name':'Too small','size':{'x':1,'y':1},'height':1}
        with patch.object(pp,'_get_profile',return_value=profile),patch.object(pp,'_open_project') as opened:
            self.page.on_message({'type':'prepare_selection','included':[self.page._open_parts[0]['member']],'margin':0})
            self.assertEqual(self.page.messages[-1]['type'],'error')
            opened.assert_not_called()

    def test_category_save_failure_is_reported_without_phantom_changes(self):
        with patch.object(self.page,'_save_library',return_value=False):
            self.page.on_message({'type':'category','action':'create','name':'Cannot save'})
        self.assertEqual(self.page.messages[-1]['type'],'error')
        self.assertEqual(self.page._categories()[0],{})

    def test_png_cover_inside_3mf_zip_and_preview_does_not_extract(self):
        model=io.BytesIO()
        with zipfile.ZipFile(model,'w') as archive:archive.writestr('Metadata/thumbnail.png',PNG)
        path=os.path.join(self.root,'preview.zip')
        with zipfile.ZipFile(path,'w') as archive:archive.writestr('model.3mf',model.getvalue())
        self.page.send({'type':'scan'})
        self.page.send({'type':'thumbnail_source','path':path,'key':'zip','manual':True})
        uri=self.page.messages[-1]['uri']
        self.assertTrue(uri.startswith('data:image/png;base64,'))
        self.assertFalse(os.path.exists(os.path.join(self.root,'model.3mf')))

    def test_package_registration_works_without_a_storage_callback(self):
        # OrcaSlicer 2.5.3 does not expose plugin storage during discovery.
        with patch.object(pp.orca.host.plugin, "storage", side_effect=RuntimeError(
            "plugin.storage() must be called from a plugin callback"
        )) as storage, patch.object(pp.orca, "register_capability") as register:
            pp.PlatePilotPlugin().register_capabilities()
        storage.assert_not_called()
        register.assert_called_once_with(pp.PlatePilotPage)
