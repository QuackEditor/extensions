import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import release as r


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        r.git("init", "-q", "-b", "main")
        r.git("config", "user.name", "Author")
        r.git("config", "user.email", "author@example.org")
        self.path = Path("quack.json")
        self.path.write_text('{"id":"pond.tools", "version":"0.1.0", "api":1}\n')
        self.commit("Initial commit")

    def commit(self, message):
        r.git("add", "quack.json")
        r.git("commit", "--allow-empty", "-qm", message)
        return r.git("rev-parse", "HEAD")

    def test_quack_commit_policy(self):
        self.assertEqual(r.bump(["fix: first", "feat(menu): second"]), "minor")
        self.assertEqual(r.bump(["refactor!: change API"]), "minor")
        self.assertEqual(r.bump(["chore: update\n\nBREAKING CHANGE: remove command"]), "minor")
        for kind in ("fix", "perf", "revert"):
            self.assertEqual(r.bump([f"{kind}(tab): preview"]), "patch")
        self.assertFalse(r.bump(["docs: guide", "ci: workflow", "Merge pull request #1"]))

    def test_first_release_and_template(self):
        self.assertFalse(r.plan()[0])
        self.path.write_text('{"id":"example.duckling","version":"0.1.0"}')
        self.commit("feat: count words")
        self.assertFalse(r.plan()[0])
        self.path.write_text('{"id":"pond.words","version":"1.0.0"}')
        head = self.commit("chore: choose a publisher")
        with patch.dict(os.environ, GITHUB_SHA=head, TAG="v1.0.0"), patch.object(r, "api") as api:
            api.side_effect = [{"sha": head}, {"html_url": "first"}]
            r.publish()
            api.assert_called_with("releases", tag_name="v1.0.0", target_commitish=head, name="v1.0.0",
                                   body=r.git("log", "--no-merges", "--format=- %s (%h)", "HEAD"))

    def test_tagged_manifest_and_next_release(self):
        for tag in ("v1.9.9", "1.10.0", "v2.0.0-beta", "other"):
            r.git("tag", tag)
        self.commit("ci: add releases")
        self.assertFalse(r.plan()[0])
        head = self.commit("feat: word count")
        tag, _, text = r.plan()
        self.assertEqual(tag, "v1.11.0")
        self.assertEqual(text, self.path.read_text().replace("0.1.0", "1.11.0"))

        # Use local Git objects in place of GitHub's tree, commit and release endpoints.
        def api(endpoint, **data):
            if endpoint == "commits/HEAD":
                return {"sha": r.git("rev-parse", "main")}
            if endpoint == "git/trees":
                self.assertEqual(data["base_tree"], r.git("rev-parse", "HEAD^{tree}"))
                self.assertEqual(data["tree"], [dict(path="quack.json", mode="100644", type="blob", content=text)])
                self.path.write_text(text)
                r.git("add", "quack.json")
                tree = r.git("write-tree")
                r.git("restore", "--source=HEAD", "--staged", "--worktree", "quack.json")
                return {"sha": tree}
            if endpoint == "git/commits":
                self.assertEqual(data["parents"], [head])
                return {"sha": r.git("commit-tree", data["tree"], "-p", head, "-m", data["message"])}
            if endpoint == "git/refs/heads/main":
                self.assertEqual(data["method"], "PATCH")
                self.assertIs(data["force"], False)
                r.git("merge", "--ff-only", data["sha"])
                return {}
            self.assertEqual(endpoint, "releases")
            self.assertEqual(data["target_commitish"], r.git("rev-parse", "main"))
            self.assertEqual(data["tag_name"], tag)
            self.assertIn("feat: word count", data["body"])
            r.git("tag", tag, data["target_commitish"])
            return {"html_url": tag}

        with patch.dict(os.environ, GITHUB_SHA=head, GITHUB_REF="refs/heads/main", TAG=tag), patch.object(r, "api", api):
            r.publish()
            r.publish()  # A retry cannot create a duplicate.
        self.assertEqual(r.git("rev-parse", "main"), r.git("rev-parse", tag))
        self.assertEqual(r.git("rev-parse", "main^"), head)
        self.assertFalse(r.plan()[0])
        self.assertEqual(json.loads(r.git("show", tag + ":quack.json"))["version"], "1.11.0")
        self.commit("fix: off by one")
        self.assertEqual(r.plan()[0], "v1.11.1")

    def test_concurrent_push_blocks_tag_creation(self):
        r.git("tag", "v0.1.0")
        head = self.commit("fix: off by one")
        with patch.dict(os.environ, GITHUB_SHA=head, GITHUB_REF="refs/heads/stable", TAG="v0.1.1"), patch.object(r, "api") as api:
            api.side_effect = [{"sha": head}, {"sha": "tree"}, {"sha": "target"}, RuntimeError("not a fast-forward")]
            with self.assertRaisesRegex(RuntimeError, "fast-forward"):
                r.publish()
            api.assert_called_with("git/refs/heads/stable", method="PATCH", sha="target", force=False)

    def test_retry_after_branch_update_reuses_version(self):
        r.git("tag", "v0.1.0")
        self.commit("fix: off by one")
        tag, _, text = r.plan()
        self.path.write_text(text)
        head = self.commit(f"chore: release {tag}")
        with patch.dict(os.environ, GITHUB_SHA=head, TAG=tag), patch.object(r, "api") as api:
            api.side_effect = [{"sha": head}, {"html_url": tag}]
            r.publish()
            self.assertEqual(api.call_args.args, ("releases",))
            self.assertEqual(api.call_args.kwargs["target_commitish"], head)
            self.assertEqual(api.call_args.kwargs["tag_name"], "v0.1.1")

    def test_stale_results_cannot_publish(self):
        r.git("tag", "v1.0.0")
        head = self.commit("fix: off by one")
        with patch.dict(os.environ, GITHUB_SHA=head, TAG="v1.0.1"), patch.object(r, "api") as api:
            api.return_value = {"sha": "a" * 40}
            r.publish()
            api.assert_called_once_with("commits/HEAD")
            r.git("tag", "v2.0.0", "HEAD^")
            api.return_value = {"sha": head}
            with self.assertRaisesRegex(ValueError, "base changed"):
                r.publish()
            self.assertEqual(api.call_count, 2)

    def test_unrelated_tag_is_not_a_release_base(self):
        r.git("switch", "-qc", "experiment")
        self.commit("feat: experimental")
        r.git("tag", "v2.0.0")
        r.git("switch", "-q", "main")
        self.commit("fix: unrelated")
        with self.assertRaisesRegex(ValueError, "not based on this branch"):
            r.plan()
