import base64
import contextlib
import hashlib
import io
import os
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import registry as r

URL = "https://github.com/duck/pond"
PIN = "a" * 40


class RegistryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "entries"
        self.folder.mkdir()
        self.entry = dict(repository=URL)
        (self.folder / "duck.pond.json").write_text(json.dumps(self.entry))
        self.info = dict(full_name="duck/pond", private=False, disabled=False, archived=False,
                         owner=dict(login="duck"), stargazers_count=4, topics=["Git"])
        self.manifest = dict(id="duck.pond", name="Pond", version="1.10.0", api=1,
                             main="main.ts", commands=dict(test=dict(title="Test")))

    def fake(self, path):
        data = json.dumps(self.manifest).encode()
        readme = b"## Usage\r\n\r\nHello **Quack** [Source](main.ts)\r\n"
        # A solid 1600 × 20 PNG.
        shot = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAABkAAAAAUAQAAAAD9uMzRAAAAG0lEQVRIx+3BMQEAAADCoPVPbQ0PoAAAAIBHAw+0AAEhOfaAAAAAAElFTkSuQmCC")
        if path == "duck/pond":
            return self.info
        if "/tags?" in path:
            return [dict(name="v" + v, commit=dict(sha=sha)) for v, sha in
                    [("1.9.0", "b"*40), ("1.10.0", PIN), ("1.11.0-beta", "c"*40)]]
        if path.endswith("/trees/" + PIN + "?recursive=1"):
            return dict(truncated=False, tree=[
                dict(type="blob", mode="100644", sha=sha, size=len(content), path=name)
                for name, sha, content in [("quack.json", PIN, data), ("main.ts", "d"*40, data),
                                           ("preview.png", "e"*40, shot), ("README", "d"*40, data),
                                           ("README.md", "f"*40, readme)]])
        if path.endswith("/blobs/" + "f"*40):
            return dict(content=base64.b64encode(readme).decode())
        if path.endswith("/blobs/" + "e"*40):
            return dict(content=base64.b64encode(shot).decode())
        if path.endswith("/blobs/" + PIN):
            return dict(content=base64.b64encode(data).decode())
        self.fail("unexpected fetch " + path)

    def test_tag_updates(self):
        item = dict(id="duck.pond", tag="v1.10.0", commit=PIN)
        index = dict(extensions=[item])
        (self.folder / "duck.removed.json").write_text('{"delisted":true}')
        with patch.object(r, "api", self.fake):
            self.assertFalse(r.tag_updates(self.folder, index))  # ignore prereleases
            self.assertTrue(r.tag_updates(self.folder, dict(extensions=[])))
            item["tag"] = "v1.9.0"
            self.assertTrue(r.tag_updates(self.folder, index))
            item.update(tag="v1.10.0", commit="d" * 40)
            self.assertTrue(r.tag_updates(self.folder, index))
        with patch.object(r, "api", return_value=[]):
            self.assertFalse(r.tag_updates(self.folder, index))  # pinned, no stable tag
        with patch.object(r, "api", side_effect=OSError("offline")):
            with self.assertRaises(OSError):
                r.tag_updates(self.folder, index)

    def test_large_theme_pack(self):
        palette = dict(name="Lagoon", base="Nord", colors=dict(bg="#19232d", pane="#141d26", function="#7adfcf", blue="#9ca2ec"))
        self.manifest.pop("main")
        self.manifest.pop("commands")
        self.manifest.update(api=3, themes={f"lagoon{i}": palette for i in range(512)})
        self.assertGreater(len(json.dumps(self.manifest)), 65536)
        with patch.object(r, "api", self.fake):
            entry = r.collect(self.entry, self.root)
            self.assertNotIn("themes", entry)
            self.manifest["snippets"] = {"*": {"large": "x" * 65536}}
            with self.assertRaisesRegex(ValueError, "64 KiB"):
                r.collect(self.entry, self.root)
            self.manifest["description"] = "x" * (512 << 10)
            with self.assertRaisesRegex(ValueError, "oversized file"):
                r.collect(self.entry, self.root)

    def test_build(self):
        with patch.object(r, "api", self.fake):
            r.build(self.folder, self.root)
            value = json.loads((self.root / "registry.json").read_bytes())["extensions"][0]
            self.assertEqual(value["commit"], PIN)
            self.assertEqual(value["version"], "1.10.0")
            self.assertEqual(value["readme"], "Usage\n\nHello Quack Source")
            self.assertEqual(value["readmeMarkdown"], "## Usage\r\n\r\nHello **Quack** [Source](main.ts)\r\n")
            self.assertNotIn("readmeRuns", value)
            self.assertEqual(value["categories"], ["Git"])
            self.assertEqual(value["repository"], URL + ".git")
            self.manifest["permissions"] = dict(project="write")
            with self.assertRaises(ValueError):
                r.build(self.folder, self.root)
            self.manifest.pop("permissions")
            self.manifest["version"] = "1.9.0"
            with self.assertRaises(ValueError):
                r.build(self.folder, self.root)
            self.info["archived"] = True
            with self.assertRaises(ValueError):
                r.build(self.folder, self.root)

    def test_submission_and_delisting(self):
        for url in ("file:///tmp", URL + "?t", "https://github.com.evil/a/b", URL + "/../x", 123):
            with self.assertRaises(ValueError):
                r.validate(dict(repository=url))
        for bad in (dict(delisted=1), {}, dict(repository=URL, commit="HEAD"), dict(repository=URL, extra=True)):
            with self.assertRaises(ValueError):
                r.validate(bad)
        (self.folder / "duck.bad.json").write_text('{"delisted":true}')
        with patch.object(r, "api", side_effect=OSError("unavailable")), contextlib.redirect_stdout(io.StringIO()):
            r.build(self.folder, self.root, publish=True)
        idx = json.loads((self.root / "registry.json").read_bytes())
        self.assertEqual(idx, dict(format=1, extensions=[], delisted=["duck.bad"]))

    def test_issue(self):
        message = io.StringIO()
        with patch.object(r, "api", self.fake), contextlib.redirect_stdout(message), \
                patch.dict(os.environ, GITHUB_REPOSITORY="QuackEditor/extensions"):
            r.submission("### Git repository\r\n\r\n" + URL + ".git", self.root)
            self.assertIn("entries%2Fduck.pond.json", message.getvalue())
            self.assertIn(PIN, message.getvalue())
            with self.assertRaises(ValueError):
                r.submission("### Git repository\n" + URL + " $(bad)", self.root)

    def test_archived_and_outage(self):
        self.info["archived"] = True
        with patch.object(r, "api", self.fake), contextlib.redirect_stdout(io.StringIO()):
            r.build(self.folder, self.root, publish=True)
        self.assertEqual(json.loads((self.root / "registry.json").read_bytes())["extensions"], [])
        with patch.object(r, "api", side_effect=OSError("unavailable")), contextlib.redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
            r.build(self.folder, self.root, publish=True)

    def test_media(self):
        self.assertNotIn(b"<script>", r.tool("readme", b"Hi\n\n<script>alert(1)</script>"))
        with self.assertRaises(ValueError):
            r.tool("icon", b"<svg></svg>")
        self.manifest["screenshots"] = ["preview.png"]
        with patch.object(r, "api", self.fake):
            entry = r.collect(self.entry, self.root)
        self.assertEqual(entry["screenshotPaths"], ["preview.png"])
        normal, = entry["screenshots"]
        hi = entry["screenshots2x"][normal]
        for digest, width in [(normal, 800), (hi, 1600)]:
            png = (self.root / "images" / (digest + ".png")).read_bytes()
            self.assertEqual(hashlib.sha256(png).hexdigest(), digest)
            self.assertEqual(int.from_bytes(png[16:20], "big"), width)
