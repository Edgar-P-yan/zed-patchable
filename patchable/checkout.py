"""Bootstrap an independent local checkout and make the public remote fetch-only."""
import os, subprocess, sys
from pathlib import Path

BASE = Path("patchable/personal-base")

def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()

def protect():
    branch = git("branch", "--show-current")
    if not branch:
        sys.exit("Switch to your private branch first")
    remotes = git("remote").splitlines()
    for remote in remotes:
        if remote != "personal":
            git("config", "--replace-all", f"remote.{remote}.pushurl", "DISABLED")
            if git("remote", "get-url", "--push", "--all", remote) != "DISABLED":
                sys.exit("Check public push URLs")
    git("config", "remote.pushDefault", "personal")
    git("config", f"branch.{branch}.pushRemote", "personal")
    if "personal" in remotes:
        urls = git("remote", "get-url", "--push", "--all", "personal").splitlines()
        if urls != [git("remote", "get-url", "personal")] or (
                "origin" in remotes and urls[0] == git("remote", "get-url", "origin")):
            sys.exit("Check private remote URLs")
        git("config", f"branch.{branch}.remote", "personal")
        git("config", f"branch.{branch}.merge", "refs/heads/" + branch)
    if "origin" not in remotes:
        sys.exit("Add the distribution with git remote add origin PUBLIC_URL, then rerun setup")

def bootstrap(public, target):
    distribution = public.as_uri()
    if "origin" in git("remote").splitlines():
        distribution = git("remote","get-url","origin")
    if not target.exists():
        if not git("branch", "--show-current"):
            sys.exit("Select the public distribution branch first")
        tip = git("rev-parse", "HEAD")
        git("clone", "--no-local", "--single-branch", "--depth=1", public.as_uri(), str(target))
        if git("rev-parse", "HEAD", cwd=target) != tip:
            sys.exit("Distribution changed during setup")
        git("switch", "-c", "my-zed", cwd=target)
        os.chdir(target)
        if distribution != public.as_uri():
            git("remote","set-url","origin",distribution)
        protect()
        BASE.write_text(tip+"\n")
        git("add", str(BASE))
        git("commit", "-m", "Record initial Zed Patchable base", "--", str(BASE))
    else:
        if not (target/".git").is_dir() or not (target/BASE).is_file():
            sys.exit(f"Unrecognized Personal checkout at {target}. Inspect it before setup.")
        if git("remote","get-url","origin",cwd=target) not in (public.as_uri(), distribution):
            sys.exit("Different distribution. Run setup in the existing Personal checkout.")
    os.chdir(target)
    os.execv(sys.executable, [sys.executable, "patchable/zed", "setup"])
