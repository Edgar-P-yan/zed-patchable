# Zed Patchable on macOS

Use a recent Git, Python 3.9+, rustup, CMake, rsync and full Xcode with the Metal compiler and accepted license. See [Zed's macOS prerequisites](../docs/src/development/macos.md). Allow several GB and time for the first Cargo build. This local distribution targets macOS. Upstream also supports Linux and Windows.

Start in the delivered checkout or clone its distribution branch from a local copy. Substitute the absolute path to the fork.

```sh
git clone --depth 1 --branch patchable file:///absolute/path/to/zed-patchable my-zed
cd my-zed
patchable/zed setup
patchable/zed open dev
```

Setup creates or reuses personal and builds Dev. It installs Zed Patchable.app and Zed Patchable Dev.app in `~/Applications`. Each launcher follows the current selection. Until the first approved install, Stable displays installation instructions. With ZED_PATCHABLE_HOME set, launchers stay under that directory in Applications. The local distribution branch is patchable. A clone's origin is the distribution. The original source URL and pinned revision live in patchable/upstream and patchable/base.

## Daily use

Record each patch and its test in [the inventory](../CUSTOM_PATCHES.md). Stage the intended files, including new ones. Dev reports exclusions and builds the entire index in an isolated source directory. Use targeted Cargo tests for the changed crate.

```sh
patchable/zed status
git add -p
git add CUSTOM_PATCHES.md
git diff --cached
patchable/zed dev
patchable/zed open dev
# After testing and approval
git commit -m 'Describe the customization'
patchable/zed install --approved
patchable/zed open stable
patchable/zed rollback
```

Install verifies the signed Dev bundle and committed tree, copies the tested executable into a separately signed Stable bundle and runs a temporary-profile launch check before switching selection. Both use Cargo's incremental dev profile with debug assertions off, embedded assets, the dev channel and stock updates disabled. Expect lower performance than upstream's optimized release. Use the open commands after closing that channel yourself. Switching a selection leaves running sessions alone.

Under `~/Library/Application Support/Zed Patchable`, builds holds versioned apps, selection.json records current and previous choices, profiles/Dev and profiles/Stable hold data including config, logs and cache. source and target are disposable build caches. Set ZED_PATCHABLE_HOME to a dedicated absolute directory before setup and keep it consistent for isolated tests. Never copy a live profile. Back up closed profiles before migrations. Rollback switches binaries only and requires a previous installation.

## Updates

Start clean on personal. Choose one line. Replace main with a release tag to pin a release.

```sh
patchable/zed update main
# For followers of a published fork instead
patchable/zed sync patchable
```

Direct updates replay the whole fork. Sync replays only personal commits since the shared tip recorded by setup or the last sync. Keep these histories separate. Shallow followers need origin available to fetch missing history.

Save the printed recovery ref. During conflicts run the printed commands from the repository root. They use a saved copy of the tooling in Git metadata in case the rebase has not yet restored patchable/zed. Resolve conflicts by preserving upstream improvements and reapplying local behavior. For an upstream README conflict use `patchable/zed notice` to prepend only the saved prefix to the new original. Inspect the result, stage resolved files and run `patchable/zed continue`. Cancel with `patchable/zed abort`. Candidate branches remain available.

Inspect range-diff for changed (!), dropped (<), added (>) or empty commits. Check every inventory entry in Dev. Restore missing behavior or document verified upstream replacements. Commit repairs and run `patchable/zed review` to repeat checks. Run `patchable/zed accept` to move personal to the tested candidate. Install separately after approval. After acceptance use `git for-each-ref refs/patchable/recovery` and `git switch -c recovered refs/patchable/recovery/REPLACE_ID` to inspect the old tip without rewriting personal.
