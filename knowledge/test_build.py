"""Регрессионные тесты генератора; запуск: python -m unittest discover -s knowledge -p 'test_*.py'."""
import json
import tempfile
import unittest
from pathlib import Path
from build import build

class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/"originals").mkdir()
    def manifest(self, **changes):
        a=dict(slug="five-whys",registry_id="R037",publish=True,body_reviewed=True,source_url="https://dzen.ru/example")
        a.update(changes)
        (self.root/"cycle-01.json").write_text(json.dumps({"articles":[a]}),encoding="utf-8")
    def original(self, **changes):
        a=dict(registry_id="R037",title="Тест <script>",paragraphs=["Текст & проверка"])
        a.update(changes)
        (self.root/"originals/five-whys.json").write_text(json.dumps(a),encoding="utf-8")
    def test_draft(self):
        self.manifest(publish=False)
        self.assertEqual(build(self.root),0)
        self.assertFalse((self.root/"generated/five-whys.html").exists())
    def test_unreviewed(self):
        self.manifest(body_reviewed=False)
        with self.assertRaises(ValueError): build(self.root)
    def test_valid(self):
        self.manifest()
        self.original()
        self.assertEqual(build(self.root),1)
        p=(self.root/"generated/five-whys.html").read_text(encoding="utf-8")
        self.assertIn("&lt;script&gt;",p)
        self.assertIn("Текст &amp; проверка",p)
        self.assertIn("noindex",p)
        self.assertIn("https://dzen.ru/example",p)
    def test_wrong_id(self):
        self.manifest()
        self.original(registry_id="R000")
        with self.assertRaises(ValueError): build(self.root)
    def test_invalid_slug(self):
        self.manifest(slug="../escape")
        with self.assertRaises(ValueError): build(self.root)
    def test_invalid_url(self):
        self.manifest(source_url="javascript:alert(1)")
        self.original()
        with self.assertRaises(ValueError): build(self.root)
    def test_unpublish(self):
        self.manifest()
        self.original()
        build(self.root)
        self.manifest(publish=False)
        build(self.root)
        self.assertFalse((self.root/"generated/five-whys.html").exists())

if __name__=="__main__": unittest.main()
