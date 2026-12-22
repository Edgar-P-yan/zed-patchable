# Zed customizations

- **Separate profiles** (active) — In crates/zed/src/main.rs and crates/paths/src/paths.rs, packaged executables select Dev or Stable settings, state, logs and caches. Change a Dev setting and confirm Stable and stock retain theirs. Check each profile's logs after launch.
- **Local bundles** (active) — patchable/zed embeds resources, disables upstream updates and selects signed macOS builds. Test setup, Dev, approved installation and rollback. Check the selection with status.
- **Candidate replay** (active) — patchable/replay.py keeps branch tips recoverable during updates. Simulate an early conflict using the saved helper in Git metadata, abort, retry and compare range-diff and the README suffix before acceptance.
- **Bundle identity and Keychain** (active) — release_channel and zed_credentials_provider use per-app display names, IDs and macOS Keychain keys instead of development credential files. Check About and verify separate test sign-ins in each app.
- **Finder launchers** (active) — patchable/zed and patchable/launcher.m create signed applications for both channels during setup. Run Contents/MacOS/Launcher --resolve in each bundle and compare with status after promotion or rollback.
