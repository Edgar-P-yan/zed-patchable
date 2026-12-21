# Zed customizations

- **Separate profiles** (active) — In crates/zed/src/main.rs and crates/paths/src/paths.rs, packaged executables select Dev or Stable settings, state, logs and caches. Change a Dev setting and confirm Stable and stock retain theirs. Check each profile's logs after launch.
- **Local bundles** (active) — patchable/zed embeds resources, disables upstream updates and selects signed macOS builds. Test setup, Dev, approved installation and rollback. Check the selection with status.
