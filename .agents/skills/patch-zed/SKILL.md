---
name: patch-zed
description: Customize Zed in its private Personal checkout, maintain shared Patchable tooling, sync updates, preview changes in Dev, install approved builds and roll back.
---

# Patch Zed

Read the repository instructions and patchable/guide.md. Run `patchable/zed status` to locate both checkouts. Verify the current directory, branch and remotes before editing. Preserve existing work. Leave installed snapshots and live profiles untouched.

## Route the request

- **Public `zed-patchable`** owns reusable patching infrastructure, build scripts, launchers, updates, docs and this skill. Make tooling fixes here. Run `patchable/zed update main` here to rebase only the shared tooling onto a requested original upstream release.
- **Private `zed-personal`** owns the user's features, preferences and actual `CUSTOM_PATCHES.md` entries. Both Zed Patchable and Zed Patchable Dev build and install from this checkout. Its branch tracks the private `personal` remote when configured. Otherwise keep commits local. Its `origin` is the public distribution for fetching only.
- For mixed work, fix Patchable first, sync Personal, then implement the private changes. Keep local work local unless publication is requested. Verify private visibility and the push destination before pushing personal commits. Never send Personal history to the shared repository.

## Bring patches forward

Before new customizations, check the private branch for changes from other machines and check for updates to Patchable. From a clean Personal branch, use `zed-patchable sync` to rebase only the personal series onto the latest Patchable base. Never rebase Personal straight onto the original project. On a new machine follow the guide to restore remotes and deepen shallow history as needed.

For either rebase, keep the old base and recovery ref. Follow the guide for conflicts, continuation, abort and recovery. Use `git range-diff` to compare the series. Verify shared functionality after an upstream update. After private sync, check every active entry in `CUSTOM_PATCHES.md`, restore any lost behavior and document upstream replacements. Test the candidate in Dev before adopting it. Keep promotion separate. Never force-push automatically.

## Preview and install from Personal

1. Inspect the worktree and index. Make a focused change. Include its name, purpose, affected areas, verification steps and status in `CUSTOM_PATCHES.md` in the same commit.
2. Stage only intended files, including new ones. Review `git diff --cached`. Keep unrelated staged work out of the preview and commit.
3. Run `git diff --cached --check` and `zed-patchable dev`. Verify the requested behavior in Zed Patchable Dev with isolated data. A successful launch alone cannot establish that the feature works.
4. For a preview, leave Stable running and tell the user how to try Dev. After approval, commit the reviewed tree, run `zed-patchable install --approved` and verify the selection. If the tree changed, test Dev again first. Explain when the update takes effect and how to run `zed-patchable rollback`.
