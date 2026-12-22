# Zed Patchable for macOS

```text
zed-industries/zed  →  zed-patchable (shared tooling)  →  zed-personal (private patches)
                       update from upstream               sync from origin
                                                          ↓
                                              Zed Patchable and Zed Patchable Dev
```

Install recent Git, Python 3.9+, rustup, CMake, rsync and full Xcode with Metal and the license accepted. See [Zed's prerequisites](../docs/src/development/macos.md). Allow tens of GB for Cargo. Use a configured Git identity and put ~/.local/bin on PATH.

## First machine

Set PUBLIC_URL to a distribution URL, including a file URL for a local distribution. An existing maintainer checkout can start at setup.

```sh
git clone --depth 1 "$PUBLIC_URL" zed-patchable
cd zed-patchable
patchable/zed setup
cd ../zed-personal
zed-patchable status
zed-patchable open dev
# After testing and approval
zed-patchable install --approved
zed-patchable open stable
```

Setup creates or reuses an independent sibling on my-zed from the committed public tip. It records patchable/personal-base privately, verifies Dev, and binds ~/.local/bin/zed-patchable and both Finder apps in ~/Applications to Personal. Each launcher's Contents/MacOS/Launcher accepts --source and --resolve. Stable requires an approved installation. Existing sessions keep their own snapshots.

Personal uses the distribution’s origin when configured, otherwise it fetches from the local distribution checkout. Keep its default branch selected. For direct hosted updates, verify the distribution URL and use `git remote set-url origin "$PUBLIC_URL"` in Personal, then run setup from Personal. Public pushes are disabled there. With no personal remote, keep commits local.

## Repository storage

Keep complete upstream ancestry in both canonical repositories. Local bare repositories work as remotes without hosting. Keep working clones shallow using the clone commands here. Use file:// URLs for local sources so Git honors depth. Sync deepens the recorded series in batches if needed.

Before sending a rebased series from a shallow clone, fetch the exact new upstream base into the full distribution repository and the new distribution base into the full private repository. Preserve prior tips and verify ancestry and connectivity. Never enable shallow updates on the receiving repositories. Publishing a rewritten branch remains a separate coordinated operation.

## Second machine

Only host Personal after verifying private visibility and the destination. Seed a separate empty private repository with complete ancestry from a full clone. Never push private commits to the public distribution. For an existing private remote set PRIVATE_URL to its URL.

```sh
git clone --depth 1 --origin personal --branch my-zed "$PRIVATE_URL" zed-personal
cd zed-personal
git remote add origin "$PUBLIC_URL"
patchable/zed setup
zed-patchable sync
```

Setup configures private tracking and push defaults. Sync checks personal first. Keep the private remote available for deepening shallow histories. To migrate older work, verify a known shared commit is an ancestor with git merge-base --is-ancestor and review its entire series before recording that SHA in patchable/personal-base in the private repository. Preserve the old tip. Never infer the boundary from a rewritten distribution.

## Daily work in Personal

Check for updates first. Keep changes and verification steps in CUSTOM_PATCHES.md. Stage only intended files, including new ones. Dev reports exclusions and builds the index in isolation.

```sh
zed-patchable sync
git add -p
git add CUSTOM_PATCHES.md
git diff --cached
zed-patchable dev
zed-patchable open dev
# After testing and approval
git commit -m 'Describe the customization'
zed-patchable install --approved
zed-patchable rollback
```

Install verifies the Dev signature and committed tree, packages the tested binary separately, signs and smoke-tests it, then atomically switches selection. Close the relevant app yourself before relaunching. Back up closed profiles before migrations. Rollback switches binaries only.

Under ~/Library/Application Support/Zed Patchable, builds contains immutable apps, selection.json records the source and selections, profiles/Stable and profiles/Dev contain user data, and source and target are build caches. Never copy a live profile. Set ZED_PATCHABLE_HOME to an isolated directory for tests, including bin and Applications.

## Distribution maintenance and recovery

Patchable uses upstream for the original project and origin for a hosted distribution when available. Run from a clean distribution branch. Replace main with a release tag as needed.

```sh
cd ../zed-patchable
patchable/zed update main
# After reviewing the comparison and disposable Personal test
patchable/zed accept
cd ../zed-personal
zed-patchable sync
# After verifying every private patch in Dev
zed-patchable accept
```

An unchanged base needs no acceptance. To select a verified sibling distribution commit explicitly use `zed-patchable sync "$(git -C ../zed-patchable rev-parse HEAD)"`. Keep publication and installation separate. Coordinate rewritten histories and retain previous shared tips for other machines. Never force-push automatically.

Save the printed recovery ref. From the repository root use the printed helper commands even if Git has temporarily removed the tooling. For an upstream README conflict use the helper's notice command to restore the prefix on the new original. Combine intended behavior with upstream improvements. Stage resolutions and run continue, or abort to return. Review range-diff for changed, dropped, empty or upstreamed patches. Audit shared compatibility changes or every personal inventory entry. Commit repairs, rerun review, then accept. Recover an old tip with `git switch -c recovered refs/patchable/recovery/REPLACE_ID`.

Shared compatibility changes in crates/zed and paths isolate profile data, state, logs and caches. release_channel and zed_credentials_provider separate display names, IDs and Keychain entries. Test these in both bundles. Packaging embeds assets and disables stock updates using the dev channel and incremental Cargo builds with debug assertions off. These builds are less optimized than upstream releases.
