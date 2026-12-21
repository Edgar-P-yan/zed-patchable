import json, os, shlex, shutil, subprocess, sys, uuid
from pathlib import Path

def run(*a, **kw):
    subprocess.run(["git", "-c", "rebase.updateRefs=false", *a], check=True, **kw)

def read(*a):
    return subprocess.check_output(["git", *a], text=True).strip()

def require(ok, message):
    if not ok:
        sys.exit(message)

def clean():
    require(not read("status", "--porcelain"), "Commit or stash remaining changes first")

def ancestor(a, b):
    return subprocess.call(["git", "merge-base", "--is-ancestor", a, b], stderr=subprocess.DEVNULL) == 0

def replay(cmd, args, preview):
    metadata = Path(read("rev-parse", "--git-path", "patchable-update"))
    helper = metadata.parent / "patchable-recovery"
    base = Path("patchable/base")
    shared = "refs/patchable/shared"
    if cmd in ("update", "sync"):
        require(not metadata.exists(), "Pending candidate: patchable/zed review or patchable/zed abort")
        clean()
        branch = read("branch", "--show-current")
        require(branch and len(args)==1 and not args[0].startswith("-"), "Use a named branch and one release or ref")
        direct = cmd == "update"
        old = base.read_text().strip() if direct else read("rev-parse", "--verify", shared)
        tip = read("rev-parse", "HEAD")
        if read("rev-parse", "--is-shallow-repository") == "true" and not ancestor(old, tip):
            run("fetch", "--unshallow", "origin")
        require(ancestor(old, tip), "Uncertain patch boundary")
        require(not read("rev-list", "--merges", old+"..HEAD"), "Inspect merges manually before replay")
        run("log", "--oneline", old+"..HEAD")
        remote = Path("patchable/upstream").read_text().strip() if direct else "origin"
        depth = ["--depth=1"] if direct and read("rev-parse","--is-shallow-repository") == "true" else []
        run("fetch", "--no-tags", *depth, remote, args[0])
        new = read("rev-parse", "FETCH_HEAD^{commit}")
        if not direct:
            read("show", new+":patchable/base")
        key = uuid.uuid4().hex[:12]
        ref = "refs/patchable/recovery/"+key
        candidate = "candidate-"+key
        run("update-ref", ref, tip)
        # A conflict can occur before the commit adding this command is replayed.
        helper.mkdir(exist_ok=True)
        for name in ("zed", "replay.py"):
            shutil.copy2(Path("patchable") / name, helper / name)
        metadata.write_text(json.dumps(dict(branch=branch, old=old, new=new, ref=ref,
                                            candidate=candidate, direct=direct)))
    require(metadata.exists(), "No pending update")
    data = json.loads(metadata.read_text())
    branch, old, new, ref, candidate, direct = (data[k] for k in ("branch","old","new","ref","candidate","direct"))
    tool = shlex.quote(str(helper / "zed"))
    print(f"Recovery: {ref}\nFor an upstream README conflict run {tool} notice"
          f"\nResolve and stage conflicts then run {tool} continue"
          f"\nRetry checks with {tool} review or cancel with {tool} abort", flush=True)
    rebasing = Path(read("rev-parse", "--git-path", "rebase-merge"))
    if rebasing.exists():
        require((rebasing/"head-name").read_text().strip()=="refs/heads/"+candidate, "Unrelated rebase")
    if cmd == "abort":
        if rebasing.exists():
            run("rebase", "--abort")
        clean()
        run("switch", branch)
        metadata.unlink()
        return
    if cmd == "notice":
        require(direct, "Only regenerate on upstream updates")
        Path("README.md").write_bytes(Path("patchable/notice").read_bytes().rstrip(b"\n")+b"\n\n" +
                                      subprocess.check_output(["git","show",new+":README.md"]))
        return
    try:
        if cmd in ("update", "sync"):
            run("switch", "-c", candidate)
            run("rebase", "--merge", "--reapply-cherry-picks", "--empty=keep", "--onto", new, old)
        elif cmd == "continue":
            require(rebasing.exists(), "No rebase pending, use patchable/zed review")
            run("rebase", "--continue", env=dict(os.environ, GIT_EDITOR="true"))
    except subprocess.CalledProcessError:
        run("diff", "--name-only", "--diff-filter=U")
        raise
    require(read("branch","--show-current")==candidate and ancestor(new,"HEAD"), "Check candidate branch")
    clean()
    if cmd == "accept":
        require(data.get("tested")==read("rev-parse","HEAD"), "Run patchable/zed review first")
        run("update-ref", "refs/heads/"+branch, "HEAD", read("rev-parse",ref))
        run("switch", branch)
        if not direct:
            run("update-ref", shared, new)
        metadata.unlink()
        return
    if old != read("rev-parse",ref):
        run("range-diff", old+".."+ref, new+"..HEAD")
    for sha in read("rev-list",new+"..HEAD").splitlines():
        if read("rev-parse",sha+"^{tree}")==read("rev-parse",sha+"^^{tree}"):
            print("Empty or upstreamed:",sha)
    if direct:
        require(Path("README.md").read_bytes()==Path("patchable/notice").read_bytes().rstrip(b"\n")+b"\n\n"+
                subprocess.check_output(["git","show",new+":README.md"]),
                "Run patchable/zed notice, inspect and commit README.md, then patchable/zed review")
        if base.read_text().strip()!=new:
            base.write_text(new+"\n")
            run("add",str(base))
            run("commit","-m","Record Zed upstream "+new[:12])
    run("diff", "--check", new, "HEAD")
    run("diff", ref, "HEAD", "--", "CUSTOM_PATCHES.md")
    print(Path("CUSTOM_PATCHES.md").read_text(), flush=True)
    preview()
    data["tested"]=read("rev-parse","HEAD")
    metadata.write_text(json.dumps(data))
    print("Verify each active patch and investigate !, < and empty entries before patchable/zed accept")
