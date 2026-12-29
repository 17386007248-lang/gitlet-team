"""CLI dispatch and staging/checkout operations."""
import re
from importlib import import_module
from importlib.util import find_spec

from .history import log_entry, merge
from .repo import Repo, Error, atomic, digest, filename, require

BAD = "Incorrect operands."
ARITY = {"init": 0, "add": 1, "commit": 1, "rm": 1, "log": 0, "global-log": 0,
         "find": 1, "status": 0, "checkout": None, "branch": 1, "rm-branch": 1,
         "reset": 1, "merge": 1}
EXTENSIONS = {"graph", "diff", "stats"}


def stage(repo, name):
    s = repo.state
    data = repo.read(name)
    tracked = repo.snapshot(repo.head)
    if name in s["remove"]:
        s["remove"].remove(name)
    if digest(data) == tracked.get(name):
        s["add"].pop(name, None)
    else:
        require(all(k == name or k.casefold() != name.casefold() for k in repo.staged()),
                "File names differ only by case.")
        s["add"][name] = repo.store(data)
    repo.save()


def remove(repo, name):
    s = repo.state
    path = repo.path(name)
    tracked = name in repo.snapshot(repo.head)
    require(tracked or name in s["add"], "No reason to remove the file.")
    s["add"].pop(name, None)
    if tracked:
        if name not in s["remove"]:
            s["remove"].append(name)
        path.unlink(missing_ok=True)
    repo.save()


def status(repo):
    s = repo.state
    planned, working = repo.staged(), repo.working()
    modified = []
    for name in sorted(planned):
        if name not in working:
            modified.append(name + " (deleted)")
        elif digest(repo.read(name)) != planned[name]:
            modified.append(name + " (modified)")
    branches = [("*" if name == s["current"] else "") + name
                for name in sorted(s["branches"])]
    for title, lines in [
        ("Branches", branches), ("Staged Files", sorted(s["add"])),
        ("Removed Files", sorted(s["remove"])),
        ("Modifications Not Staged For Commit", modified),
        ("Untracked Files", sorted(working - planned.keys())),
    ]:
        print(f"=== {title} ===")
        for line in lines:
            print(line)
        print()


def checkout(repo, args):
    s = repo.state
    if len(args) == 1:
        name = args[0]
        require(name in s["branches"], "No such branch exists.")
        require(name != s["current"], "No need to checkout the current branch.")
        oid = s["branches"][name]
        repo.update(repo.snapshot(repo.head), repo.snapshot(oid))
        s["current"] = name
        repo.advance(oid)
    else:
        require(len(args) in (2, 3) and args[-2] == "--", BAD)
        oid = repo.head if len(args) == 2 else repo.resolve(args[0])
        name = filename(args[-1])
        data = repo.blob(repo.lookup(oid, name))
        atomic(repo.path(name), data)


def run(root, argv):
    require(argv, "Please enter a command.")
    cmd, *args = argv
    if cmd in ("help", "--help", "-h"):
        print("Gitlet: " + " | ".join(ARITY))
        print("Extensions:", *(k for k in sorted(EXTENSIONS) if find_spec("extras." + k)))
        return
    require(cmd in ARITY or cmd in EXTENSIONS, "No command with that name exists.")
    if cmd == "init":
        require(not args, BAD)
        Repo(root, create=True)
        return
    repo = Repo(root)
    if cmd in EXTENSIONS:
        module = "extras." + cmd
        require(find_spec(module) is not None, "Extension not installed: " + cmd)
        import_module(module).run(repo, args)
        return
    if cmd == "commit":
        require(args and args[0].strip(), "Please enter a commit message.")
    require(ARITY[cmd] is None or len(args) == ARITY[cmd], BAD)
    arg = args[0] if args else None
    s = repo.state
    refs = s["branches"]
    if cmd == "add":
        stage(repo, arg)
    elif cmd == "rm":
        remove(repo, arg)
    elif cmd == "commit":
        require(s["add"] or s["remove"], "No changes added to the commit.")
        repo.advance(repo.make_commit(repo.staged(), [repo.head], arg))
    elif cmd == "log":
        oid = repo.head
        while oid:
            print(log_entry(repo, oid))
            parents = repo.commit(oid)["parents"]
            oid = parents[0] if parents else None
    elif cmd == "global-log":
        for oid in repo.ids():
            print(log_entry(repo, oid))
    elif cmd == "find":
        matches = [oid for oid in repo.ids() if repo.commit(oid)["message"] == arg]
        require(matches, "Found no commit with that message.")
        print(*matches, sep="\n")
    elif cmd == "status":
        status(repo)
    elif cmd == "branch":
        require(re.fullmatch(r"[\w][\w.-]*", arg), BAD)
        require(arg not in refs, "A branch with that name already exists.")
        refs[arg] = repo.head
        repo.save()
    elif cmd == "rm-branch":
        require(arg in refs, "A branch with that name does not exist.")
        require(arg != s["current"], "Cannot remove the current branch.")
        del refs[arg]
        repo.save()
    elif cmd == "checkout":
        checkout(repo, args)
    elif cmd == "reset":
        target = repo.resolve(arg)
        repo.update(repo.snapshot(repo.head), repo.snapshot(target))
        repo.advance(target)
    elif cmd == "merge":
        merge(repo, arg)
    else:
        raise Error(BAD)
