---
name: patch-zed
description: Customize Zed, preview staged changes in Zed Patchable Dev, promote approved builds, roll back and replay the fork.
---

Read AGENTS.md, patchable/guide.md and CUSTOM_PATCHES.md. Run `patchable/zed status` in the user's clone. Work on the personal branch. Preserve unrelated work, installed builds and live profiles.

1. Inspect both diffs and define a behavioral test. Make the smallest change and update a stable name, purpose, affected areas, verification and status in CUSTOM_PATCHES.md.
2. Stage just that patch including new files and the inventory entry. Review `git diff --cached`. If unrelated changes are staged, isolate the patch in a separate index before preview and commit.
3. Run `git diff --cached --check`, targeted `cargo test -p <crate> <test>` and `patchable/zed dev`. Use `patchable/zed open dev` and verify the behavior in the isolated profile. Tell the user how to try Dev. Leave Stable running.
4. Only after approval commit the tested tree and run `patchable/zed install --approved` then `patchable/zed status`. Retest any changed tree. Explain next-launch selection and `patchable/zed rollback`.

From a clean branch use `patchable/zed update main` for direct upstream or `patchable/zed sync patchable` for a shared fork. Keep the recovery ref. Follow the guide for notice regeneration, continue and abort. Review git range-diff and verify every active entry in Dev. Restore lost changes or document verified upstream replacements. Run `patchable/zed review` after repairs and `patchable/zed accept` only after review. Keep promotion separate and work local.
