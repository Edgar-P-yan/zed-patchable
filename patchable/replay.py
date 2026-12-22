import tempfile, json, os, shlex, shutil, subprocess, sys, uuid
from pathlib import Path
from checkout import BASE, protect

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

    if cmd in ("update", "sync"):
        require(not metadata.exists(), "Pending candidate: patchable/zed review or patchable/zed abort")
        clean()
        branch = read("branch", "--show-current")
        direct = cmd == "update"
        require(branch and not branch.startswith("candidate-"), "Select a regular named branch")
        require(direct != BASE.exists(), "Use update in Patchable and sync in Personal")
        require((direct and len(args)==1 and not args[0].startswith("-")) or
                (not direct and len(args) in (0,1)), "Use update REF or sync [LOCAL_SHA]")
        remotes = read("remote").splitlines()
        if not direct:
            protect()
            if "personal" in remotes:
                run("fetch","personal","refs/heads/"+branch)
                other = read("rev-parse","FETCH_HEAD")
                if not ancestor(other, "HEAD"):
                    require(ancestor("HEAD",other), "Private branches diverged. Inspect before sync.")
                    run("merge","--ff-only",other)
            base = BASE
        old = base.read_text().strip()
        tip = read("rev-parse", "HEAD")
        if read("rev-parse", "--is-shallow-repository") == "true" and not ancestor(old, tip):
            owner = "origin" if direct else "personal"
            require(owner in remotes, "Missing history from "+owner)
            # Fetch from the shallow boundary, which may be behind unpublished local commits.
            shallow = Path(read("rev-parse","--git-path","shallow"))
            while shallow.exists() and not ancestor(old, tip):
                boundaries = set(shallow.read_text().splitlines())
                edge = read("rev-list","--first-parent",tip).splitlines()[-1]
                require(edge in boundaries, "Recorded base is outside this branch")
                run("fetch","--no-tags","--depth=33",owner,edge)
                require(not shallow.exists() or edge not in shallow.read_text().splitlines(),
                        "Cannot deepen this branch from "+owner)
        require(ancestor(old, tip), "Uncertain patch boundary")
        require(not read("rev-list", "--merges", old+"..HEAD"), "Inspect merges manually before replay")
        run("log", "--oneline", old+"..HEAD")
        depth = ["--depth=1"] if read("rev-parse","--is-shallow-repository") == "true" else []
        if direct:
            remote = Path("patchable/upstream").read_text().strip()
            run("fetch","--no-tags",*depth,remote,args[0])
        elif args:
            local = Path.cwd().with_name("zed-patchable")
            require((local/".git").is_dir() and not (local/BASE).exists(), "Missing local distribution")
            require(not read("-C",str(local),"status","--porcelain")
                    and not read("-C",str(local),"branch","--show-current").startswith("candidate-"),
                    "Use a clean accepted distribution")
            require(read("-C",str(local),"rev-parse","HEAD")==args[0], "Specify the full local distribution HEAD")
            run("fetch","--no-tags",*depth,local.as_uri(),args[0])
        else:
            head = read("ls-remote","--symref","origin","HEAD").splitlines()[0].split()
            require(head[0]=="ref:" and not head[1].startswith("refs/heads/candidate-"), "Check distribution HEAD")
            run("fetch","--no-tags",*depth,"origin",head[1])
        new = read("rev-parse", "FETCH_HEAD^{commit}")
        if not direct:
            require(read("show", new+":patchable/upstream")==Path("patchable/upstream").read_text().strip()
                    and not read("ls-tree",new,"--",str(BASE)), "Not the public Zed distribution")
            read("show",new+":patchable/base")
        if old == new:
            print("Already current",old)
            return
        key = uuid.uuid4().hex[:12]
        ref = "refs/patchable/recovery/"+key
        candidate = "candidate-"+key
        run("update-ref", ref, tip)
        # A conflict can occur before the commit adding this command is replayed.
        helper.mkdir(exist_ok=True)
        for name in ("zed", "replay.py", "checkout.py"):
            shutil.copy2(Path("patchable") / name, helper / name)
        metadata.write_text(json.dumps(dict(branch=branch, old=old, new=new, ref=ref,
                                            candidate=candidate, direct=direct)))
    require(metadata.exists(), "No pending update")
    data = json.loads(metadata.read_text())
    branch, old, new, ref, candidate, direct = (data[k] for k in ("branch","old","new","ref","candidate","direct"))
    if not direct:
        base = BASE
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
            run("switch", "-c", candidate, new if old == tip else tip)
            if old != tip:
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
        require(not BASE.exists(), "Private base in public tree")
    if not base.exists() or base.read_text().strip()!=new:
        base.write_text(new+"\n")
        run("add",str(base))
        run("commit","-m","Record Zed "+("upstream " if direct else "distribution ")+new[:12])
    run("diff", "--check", new, "HEAD")
    run("diff", ref, "HEAD", "--", "CUSTOM_PATCHES.md")
    print(Path("CUSTOM_PATCHES.md").read_text(), flush=True)
    if direct:
        run("diff","--stat",new,"HEAD")
        with tempfile.TemporaryDirectory() as sandbox:
            root = Path(sandbox)
            run("clone","--no-local","--single-branch","--depth=1",Path.cwd().as_uri(),str(root/"zed-patchable"))
            subprocess.run([root/"zed-patchable/patchable/zed","setup"],check=True,
                           env=dict(os.environ,ZED_PATCHABLE_HOME=str(root/"sandbox")))
    else:
        preview()
    data["tested"]=read("rev-parse","HEAD")
    metadata.write_text(json.dumps(data))
    print("Verify each active patch and investigate !, < and empty entries before patchable/zed accept")
