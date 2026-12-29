#!/usr/bin/env python3
"""Read GitHub objects as data. Never clone or run submitted repositories."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "entry.schema.json").read_text())
ID = re.compile(r"[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*)+")
TAG = re.compile(r"v?([0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9})")
SHA = re.compile(SCHEMA["properties"]["commit"]["pattern"])
REPO = re.compile(SCHEMA["properties"]["repository"]["pattern"])
MAX = 8 << 20


def repository(url):
    if not isinstance(url, str) or not REPO.fullmatch(url) or url.endswith(".git.git"):
        raise ValueError("use https://github.com/owner/repository")
    return url.removesuffix(".git")


def unique(pairs):
    entry = dict(pairs)
    if len(entry) != len(pairs):
        raise ValueError("duplicate key")
    return entry


def validate(entry):
    if not isinstance(entry, dict):
        raise ValueError("expected an object")
    if len(entry) == 1 and entry.get("delisted") is True:
        return
    if "repository" not in entry or set(entry) - {"repository", "commit"}:
        raise ValueError("expected repository and optional commit")
    repository(entry["repository"])
    if "commit" in entry and (not isinstance(entry["commit"], str) or not SHA.fullmatch(entry["commit"])):
        raise ValueError("invalid starting commit")


def tool(command, data):
    p = subprocess.run([ROOT / "quack-registry", command], input=data,
                       capture_output=True, timeout=20)
    if p.returncode:
        # Keep newlines and workflow commands from extension text out of CI logs.
        raise ValueError(command + ": " + repr(p.stderr[:300]))
    return p.stdout


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(path):
    req = urllib.request.Request("https://api.github.com/repos/" + path,
                                 headers={"User-Agent": "quack-extensions"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as res:
        data = res.read(MAX + 1)
        if len(data) > MAX:
            raise ValueError("API response too large")
        return json.loads(data)


def latest_tag(repo):
    # Numeric order, independent of the order in which GitHub returns tags.
    versions = []
    for page in range(1, 21):
        tags = api(f"{repo}/tags?per_page=100&page={page}")
        for tag in tags:
            m = TAG.fullmatch(tag["name"])
            if m:
                versions.append((tuple(map(int, m[1].split("."))), tag["name"], tag["commit"]["sha"]))
        if len(tags) < 100:
            break
    else:
        raise ValueError("too many tags")
    if versions:
        _, tag, sha = max(versions)
        return tag, sha
    return "", ""


def release(repo, initial):
    tag, sha = latest_tag(repo)
    return tag, sha or initial or api(repo + "/commits/HEAD")["sha"]


def tag_updates(folder, index):
    """Compare the same stable tags used by collect, without fetching package files."""
    published = {item["id"]: item for item in index["extensions"]}
    for path in sorted(folder.glob("*.json")):
        entry = json.loads(path.read_bytes(), object_pairs_hook=unique)
        validate(entry)
        if entry.get("delisted"):
            continue
        repo = repository(entry["repository"]).removeprefix("https://github.com/")
        tag, sha = latest_tag(repo)
        old = published.get(path.stem, {})
        if tag and (tag, sha) != (old.get("tag"), old.get("commit")):
            return True
    return False


def collect(entry, out, expected=None):
    url = repository(entry["repository"])
    repo = url.removeprefix("https://github.com/")
    info = api(repo)
    if info["private"] or info["archived"] or info["disabled"] or info["full_name"].lower() != repo.lower():
        raise ValueError("repository unavailable, moved or archived")
    tag, sha = release(repo, entry.get("commit"))
    if not SHA.fullmatch(sha):
        raise ValueError("invalid commit")
    if not tag and "commit" in entry and api(f"{repo}/commits/{sha}")["sha"] != sha:
        raise ValueError("unknown commit")
    tree = api(f"{repo}/git/trees/{sha}?recursive=1")
    if tree["truncated"]:
        raise ValueError("incomplete tree")
    files = {}
    for item in tree["tree"]:
        if item["type"] == "tree":
            continue
        path = item["path"]
        if (item["type"] != "blob" or item["mode"] not in ("100644", "100755")
                or not SHA.fullmatch(item["sha"]) or re.search(r"[\\:\x00-\x1f\x7f]", path)
                or set(path.split("/")) & {"", ".", ".."}):
            raise ValueError("unsafe file, symlink or submodule")
        files[path] = item
    if len(files) > 2000 or sum(f["size"] for f in files.values()) > 10 << 20:
        raise ValueError("repository exceeds Quack's package limits")

    def blob(path, limit):
        if path not in files or files[path]["size"] > limit:
            raise ValueError("missing or oversized file " + repr(path))
        data = api(repo + "/git/blobs/" + files[path]["sha"])
        raw = base64.b64decode(data["content"])
        if len(raw) != files[path]["size"]:
            raise ValueError("incomplete blob")
        return raw

    # Quack checks the smaller 64 KiB budget outside the themes object.
    manifest = json.loads(tool("manifest", blob("quack.json", 512 << 10)))
    if expected and manifest["id"] != expected:
        raise ValueError("ID does not match the entry filename")
    if manifest.get("main") and manifest["main"].removeprefix("./") not in files:
        raise ValueError("main file missing")
    if tag and tag.removeprefix("v") != manifest["version"]:
        raise ValueError("release tag does not match manifest version")
    result = {k: manifest[k] for k in ("id", "name", "version", "api")}
    result.update(repository=url + ".git", commit=sha, tag=tag, stars=info["stargazers_count"],
                  description=manifest.get("description") or info.get("description") or "",
                  author=manifest.get("author") or info["owner"]["login"],
                  license=manifest.get("license") or (info.get("license") or {}).get("spdx_id") or "",
                  categories=manifest.get("categories") or [
                      t for t in info.get("topics", []) if len(t) <= 40 and t not in ("quack", "quack-extension")
                  ][:10] or ["Language servers" if manifest.get("languageServers") else "Tools"],
                  issues=url + "/issues" if info.get("has_issues") else "")
    # Keep Markdown intact, including whitespace and original line endings.
    # Older editors only display the plain-text field.
    for path in sorted(files, key=lambda p: (p.lower() != "readme.md", p)):
        if path.lower() not in ("readme.md", "readme") or files[path]["size"] > 65536:
            continue
        source = blob(path, 65536)
        if path.lower() == "readme.md":
            result["readmeMarkdown"] = source.decode("utf-8")
            source = tool("readme", source)
        else:
            source = source.replace(b"\r\n", b"\n").replace(b"\t", b"    ")
        result["readme"] = source[:65536].decode("utf-8", "ignore")
        break

    def image(data):
        if len(data) > 2 << 20:
            raise ValueError("image exceeds 2 MiB after resizing")
        digest = hashlib.sha256(data).hexdigest()
        (out / "images").mkdir(parents=True, exist_ok=True)
        (out / "images" / (digest + ".png")).write_bytes(data)
        return digest

    if manifest.get("icon"):
        result["icon"] = image(tool("icon", blob(manifest["icon"], 4 << 20)))
    result["screenshots"] = []
    for path in manifest.get("screenshots", []):
        raw = blob(path, 4 << 20)
        normal = tool("screenshot", raw)
        digest = image(normal)
        result["screenshots"].append(digest)
        result.setdefault("screenshotPaths", []).append(path)
        hi = tool("screenshot2x", raw)
        if hi != normal and len(hi) <= 2 << 20:
            result.setdefault("screenshots2x", {})[digest] = image(hi)
    encode([result], [])
    return result


def encode(entries, delisted):
    data = json.dumps(dict(format=1, extensions=entries, delisted=delisted),
                      ensure_ascii=False, indent=2).encode() + b"\n"
    tool("validate", data)
    return data


def build(folder, out, publish=False):
    entries, delisted = [], []
    outages = 0
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("invalid entries directory")
    for path in sorted(folder.iterdir()):
        if (path.is_symlink() or not path.is_file() or path.suffix != ".json"
                or not ID.fullmatch(path.stem) or len(path.stem) > 64 or path.stat().st_size > 2048):
            raise ValueError("invalid entry filename or size")
        entry = json.loads(path.read_bytes(), object_pairs_hook=unique)
        validate(entry)
        if entry.get("delisted"):
            delisted.append(path.stem)
            continue
        try:
            entries.append(collect(entry, out, path.stem))
        except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as err:
            if not publish:
                raise
            if isinstance(err, OSError) and not (isinstance(err, urllib.error.HTTPError)
                                                and err.code in (404, 410, 451)):
                outages += 1
            print(f"::warning::Omitting {path.stem}: {ascii(str(err))[:400]}")
    if outages and not entries and not delisted:
        raise ValueError("all lookups failed, keeping the previous deployment")
    out.mkdir(parents=True, exist_ok=True)
    (out / "registry.json").write_bytes(encode(entries, delisted))


def submission(body, out):
    match = re.search(r"^### Git repository\s+([^\s]+)\s*\Z", body, re.M)
    if not match:
        raise ValueError("enter only the GitHub repository URL")
    entry = {"repository": repository(match[1])}
    result = collect(entry, out)
    name = result["id"]
    entry["commit"] = result["commit"]
    query = urllib.parse.urlencode(dict(filename=f"entries/{name}.json",
                                        value=json.dumps(entry, indent=2) + "\n"))
    link = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/new/main?{query}"
    print(f"Validated `{name}` at `{result['commit']}`. [Propose the entry]({link}) in a pull request. The next successful build after merge publishes the listing.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entries", type=Path, default=ROOT / "entries")
    parser.add_argument("--output", type=Path, default=ROOT / "public")
    parser.add_argument("--publish", action="store_true", help="omit broken repositories")
    parser.add_argument("--check-tags", type=Path, help="compare stable tags with this published index")
    parser.add_argument("--issue", action="store_true")
    args = parser.parse_args()
    try:
        if args.check_tags:
            changed = tag_updates(args.entries, json.loads(args.check_tags.read_bytes()))
            print("changed=" + str(changed).lower())
        elif args.issue:
            submission(os.environ["ISSUE_BODY"], args.output)
        else:
            build(args.entries, args.output, args.publish)
    except Exception as exc:
        sys.exit("Registry check failed: " + ascii(str(exc))[:500])
