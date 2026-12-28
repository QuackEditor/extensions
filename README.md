# Quack Extensions

[Browse extensions](https://quackeditor.com/extensions/) · [Submit a repository](https://github.com/QuackEditor/extensions/issues/new?template=submit.yml) · [Download registry.json](https://quackeditor.com/extensions/registry.json)

Authors keep their code in their own Git repositories. This project publishes a searchable index. Quack downloads the selected commit straight from its author. **Extensions run third-party code.** Review the source and permissions before installing. Inclusion carries no security guarantee.

## Develop an extension

[Build your first extension](docs/getting-started.md) or browse the [developer guides and API reference](docs/README.md). The same Markdown appears on [quackeditor.com](https://quackeditor.com/extensions/docs/).

## Publish an extension

Follow the [publishing guide](docs/publishing.md) to prepare a release, add listing details, submit a repository and publish updates.

The official extensions and both starters call [the shared release workflow](.github/workflows/release.yml) from their own repositories. It runs independently of the registry collector. Pin callers to a reviewed commit of this repository so they use the same revision of the workflow and [release script](release.py). Run `python3 -m unittest test_release` to check version selection and publishing with local Git repositories.

## Release notifications

Each official extension has a [notification workflow](https://github.com/QuackEditor/quack-ext-issues/blob/main/.github/workflows/notify.yml). A successful `extension / publish` job in **Release** or a manually published stable GitHub release dispatches `registry.yml` on `main`. Keep the job name in sync when upgrading the shared workflow. A successful Pages deployment waits for the public index to match its SHA-256 digest before dispatching `extensions.yml` in Quack. Scheduled checks remain enabled for third-party repositories and missed notifications.

To rotate credentials, create two fine-grained GitHub tokens owned by QuackEditor with **Actions** read and write and the default **Metadata** read permission. Limit the first to `extensions` and the second to `Quack`. Run `bash tools/configure-dispatch.sh` locally with an administrator's GitHub CLI login. It sets `REGISTRY_DISPATCH_TOKEN` on the seven official extensions and `SITE_DISPATCH_TOKEN` on this repository. Leave the template and third-party repositories out.

To retry a notification, open **Notify the extension registry** in the official extension, choose **Run workflow** on `main` and enter the run ID of a successful **Release**. Verify the registry and website runs and compare the tag and commit in both published indexes. To retry just the website, run **Quack Extensions directory** on Quack's `main`.

## Review and delisting

* Require **Validate registry** to pass before merging into `main`. Maintainers decide when to merge. No separate approval is required. Review changes to the generator and workflows separately from submissions.
* The collector reads repository metadata, Git trees and selected blobs through the GitHub API. It never checks out an extension, installs dependencies from it, or runs its build, tests or code. A read-only job validates submissions. Separate jobs post issue results and deploy Pages.
* Look for spoofed publisher IDs, repository transfers, unsafe commands and surprising privileges. Keep the existing repository for a given ID. Check the commit recorded in the build. Report suspected compromise privately to maintainers before disclosing details.
* For an urgent removal, replace the entry with `{"delisted":true}` and merge the change. The next publication removes the listing and reserves its ID. Run **Quack Extensions directory** in Quack to refresh the website immediately. Otherwise the site checks for a changed registry every five minutes. Online editors pick this up on refresh. Offline copies can be stale. Notify affected users to disable and uninstall the extension. The registry cannot delete local code or revoke a direct Git URL.

## Registry format 1

Quack reads the official [JSON index](https://quackeditor.com/extensions/registry.json). It searches locally and never calls the GitHub API for discovery.

```json
{
  "format": 1,
  "extensions": [{
    "id": "pond.tools", "name": "Pond Tools", "version": "1.2.0", "api": 1,
    "description": "Navigate the pond.", "author": "Pond Tools",
    "categories": ["Navigation"], "license": "MIT",
    "repository": "https://git.example.org/pond/tools.git",
    "commit": "0123456789abcdef0123456789abcdef01234567",
    "issues": "https://git.example.org/pond/tools/issues",
    "tag": "v1.2.0", "stars": 12, "readme": "Setup", "readmeMarkdown": "## Setup"
  }],
  "delisted": ["pond.obsolete"]
}
```

* `format` and `extensions` are required. The required entry fields are `id`, `name`, `version`, `api`, `repository` and `commit`. Use a unique lowercase publisher ID and numeric three-part version. Keep metadata on one line. The README may contain line breaks. URLs must use HTTPS and a plain path without credentials, redirects, escapes, query or fragment.
* `readmeMarkdown` contains the original UTF-8 source of the root `README.md` at the listed commit, up to 64 KiB. Quack and the website parse it with the same Markdown renderer. Relative links point to that commit. The `readme` field provides plain text for older clients. An extensionless `README` supplies only plain text.
* Optional `icon` and `screenshots` in the **index** contain a lowercase SHA-256 digest and an array of digests respectively. Serve each PNG at `images/<digest>.png` relative to the index. Keep it within 1200 × 1200 and 2 MiB.
* Optional `screenshots2x` maps each screenshot digest with a higher-resolution variant to that variant’s digest. The directory uses these PNGs on high-density displays and links to them at full size. Keep each within 2400 × 2400 and 2 MiB.
* Limit the index to 8 MiB and 5,000 IDs, including optional `delisted` IDs. An ID can appear only once, including delistings. Changing a listing cannot change an installed repository.

## Build and fork

Use Python 3.10+ and the Go version from Quack's go.mod. From this checkout, with Quack in a sibling folder named `Quack`, run the following commands.

```sh
(cd ../Quack && go build -o ../extensions/quack-registry ./cmd/quack-registry)
python3 -m unittest test_registry
python3 registry.py
./quack-registry validate < public/registry.json
```

Set `GITHUB_TOKEN` to a read-only token for larger builds. Normal validation fails on a bad entry. Publication uses `--publish` to omit unavailable, archived or invalid repositories with a warning. A widespread lookup failure leaves the previous deployment in place. The scheduled job retries. Enable GitHub Actions as the Pages source on a fork. The workflow publishes only the generated `public/` artifact. No service or database is required.

## Maintaining the developer docs

Edit the guides under [docs](docs/README.md). Use one level-one heading per file and relative Markdown links, including fragments. The grouped lists in `docs/README.md` set the website sidebar and reading order. Add each new page there once. Quack's directory workflow checks the docs folder every five minutes and publishes changes with the catalog.

The [reference workflow](.github/workflows/reference.yml) checks the latest **published stable** Quack release hourly or on manual dispatch. Change the API comments and schema in Quack. The workflow refreshes [the generated Markdown](docs/api/quack.md) through one pull request when the output changes. It runs the required registry check on that commit before merging. Handwritten guides use ordinary pull requests.

To regenerate locally, install Node.js and the GitHub CLI. From this repository run the following commands. You can also pass a local release checkout's `extensions/sdk` to the generator.

```sh
npm ci --prefix tools --ignore-scripts
sdk=$(mktemp -d)
bash tools/stable-sdk.sh "$sdk"
node tools/reference.mjs "$sdk"
./quack-registry docs docs
```

The last command checks the navigation, headings and links with Quack's website renderer. Build the validator as described above.
