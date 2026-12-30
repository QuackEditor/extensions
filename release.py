"""Plan and publish a Quack extension from a checkout of the caller repository."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from registry import TAG, unique


def git(*args):
    return subprocess.check_output(["git", *args], text=True).rstrip("\n")


def version(number):
    if not TAG.fullmatch("v" + number):
        raise ValueError(f"Invalid extension version {number!r}")
    return tuple(map(int, number.split(".")))


def bump(messages):
    # Match Quack's .github/gui/release.py, including its policy for breaking changes.
    patch = False
    for message in messages:
        header = re.match(r"([\w-]+)(?:\([^)]+\))?(!)?: ", message)
        if (header and (header[1] == "feat" or header[2])) or re.search(
                r"^BREAKING[ -]CHANGE: ", message, re.MULTILINE):
            return "minor"
        if header and header[1] in ("fix", "perf", "revert"):
            patch = True
    return "patch" if patch else ""


def plan():
    path = Path("quack.json")
    if path.is_symlink():
        raise ValueError("quack.json must be a regular file")
    original = path.read_bytes().decode()
    manifest = json.loads(original, object_pairs_hook=unique)
    initial = version(manifest["version"])
    if manifest["id"].startswith("example."):
        print("Choose a publisher ID in quack.json to enable releases.")
        return "", "", original

    # The registry follows the highest stable tag, including tags without a GitHub release.
    tags = [tag for tag in git("tag", "--list").splitlines() if TAG.fullmatch(tag)]
    previous = max(tags, key=lambda tag: (version(tag.removeprefix("v")), tag), default="")
    # A version-only commit can live on the tag. Its parent must be in the
    # source history. Don't silently release from an unrelated branch.
    if previous:
        ref = f"refs/tags/{previous}"
        extra = git("log", "--format=%s", "-2", f"HEAD..{ref}")
        if extra and (extra != f"chore: release {previous}" or
                      git("diff", "--name-only", f"{ref}^", ref) != "quack.json"):
            raise ValueError(f"{previous} is not based on this branch")
    revisions = f"refs/tags/{previous}..HEAD" if previous else "HEAD"
    change = bump(git("log", "-z", "--format=%B", revisions).split("\0"))
    if not change:
        print("No changes to release.")
        return "", "", original
    number = initial
    if previous:
        major, minor, patch = version(previous.removeprefix("v"))
        next_version = (major, minor + 1, 0) if change == "minor" else (major, minor, patch + 1)
        number = max(initial, next_version)
    tag = "v" + ".".join(map(str, number))
    if not TAG.fullmatch(tag):
        raise ValueError("Version exceeds the registry limit")
    print(f"Release {tag} from {revisions}")
    # Keep the author's formatting, including compact palettes in large theme packs.
    text = re.sub(r'("version"\s*:\s*)"[0-9.]+"', rf'\1"{tag[1:]}"', original, count=1)
    if json.loads(text) != {**manifest, "version": tag[1:]}:
        raise ValueError("Could not update the manifest version")
    return tag, revisions, text


def api(endpoint, *, method=None, **data):
    command = ["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{endpoint}"]
    if method:
        command += ["--method", method]
    if data:
        command += ["--input", "-"]
    return json.loads(subprocess.check_output(command, input=json.dumps(data) if data else None, text=True))


def publish():
    head = git("rev-parse", "HEAD")
    if head != os.environ["GITHUB_SHA"] or api("commits/HEAD")["sha"] != head:
        print("The default branch has advanced. Skipping this run.")
        return
    tag, revisions, text = plan()
    if not tag:
        return
    if tag != os.environ["TAG"]:
        raise ValueError("Release base changed. Re-run checks before publishing.")
    target = head
    if text.encode() != Path("quack.json").read_bytes():
        # Advance the tested branch before creating the tag. A concurrent push
        # rejects the fast-forward and leaves the version available for the next run.
        tree = api("git/trees", base_tree=git("rev-parse", "HEAD^{tree}"), tree=[
            dict(path="quack.json", mode="100644", type="blob", content=text)])
        target = api("git/commits", tree=tree["sha"], parents=[head], message=f"chore: release {tag}")["sha"]
        ref = os.environ["GITHUB_REF"]
        if not ref.startswith("refs/heads/"):
            raise ValueError("Expected a branch ref")
        api(f"git/{ref}", method="PATCH", sha=target, force=False)
    notes = git("log", "--no-merges", "--format=- %s (%h)", revisions)
    release = api("releases", tag_name=tag, target_commitish=target, name=tag, body=notes)
    print(release["html_url"])


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        tag, _, text = plan()
        if tag:
            Path("quack.json").write_bytes(text.encode())
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print(f"tag={tag}", file=out)
    elif sys.argv[1] == "publish":
        publish()
    else:
        sys.exit("Expected plan or publish")
