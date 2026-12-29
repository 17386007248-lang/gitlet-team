"""First-parent chain and two-parent commit DAG."""
from collections import deque
from datetime import datetime, timezone

from .repo import require


def log_entry(repo, oid):
    c = repo.commit(oid)
    parents = c["parents"]
    lines = ["===", "commit " + oid]
    if len(parents) == 2:
        lines.append("Merge: " + " ".join(p[:7] for p in parents))
    dt = datetime.fromtimestamp(c["time"] // 10**9, timezone.utc)
    day = "Mon Tue Wed Thu Fri Sat Sun".split()[dt.weekday()]
    month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[dt.month - 1]
    lines += [f"Date: {day} {month} {dt.day} {dt:%H:%M:%S %Y} +0000", c["message"], ""]
    return "\n".join(lines)


def distances(repo, start):
    distance = {start: 0}
    queue = deque([start])
    while queue:
        child = queue.popleft()
        for parent in repo.commit(child)["parents"]:
            if parent not in distance:
                distance[parent] = distance[child] + 1
                queue.append(parent)
    return distance


def split_point(repo, ours, theirs):
    a, b = distances(repo, ours), distances(repo, theirs)
    common = a.keys() & b.keys()
    # Common ancestors are closed under following parent edges. Removing
    # their direct parents therefore eliminates all older common ancestors.
    older = {p for oid in common for p in repo.commit(oid)["parents"]}
    latest = common - older
    require(latest, "No common ancestor.")
    return min(latest, key=lambda k: (a[k], b[k], k))


def combine(repo, base, ours, theirs):
    result, conflict = dict(ours), False
    for name in base.keys() | ours.keys() | theirs.keys():
        before, left, right = base.get(name), ours.get(name), theirs.get(name)
        if left == right or right == before:
            continue
        if left == before:
            if right is None:
                result.pop(name, None)
            else:
                result[name] = right
        else:
            a = repo.blob(left) if left else b""
            b = repo.blob(right) if right else b""
            result[name] = repo.store(b"<<<<<<< HEAD\n" + a + b"=======\n" + b + b">>>>>>>\n")
            conflict = True
    return result, conflict


def merge(repo, name):
    s = repo.state
    require(not s["add"] and not s["remove"], "You have uncommitted changes.")
    require(name in s["branches"], "A branch with that name does not exist.")
    require(name != s["current"], "Cannot merge a branch with itself.")
    left, right = repo.head, s["branches"][name]
    base = split_point(repo, left, right)
    if base == right:
        print("Given branch is an ancestor of the current branch.")
        return
    ours, theirs = repo.snapshot(left), repo.snapshot(right)
    if base == left:
        repo.update(ours, theirs)
        repo.advance(right)
        print("Current branch fast-forwarded.")
        return
    files, conflict = combine(repo, repo.snapshot(base), ours, theirs)
    message = f"Merged {name} into {s['current']}."
    repo.update(ours, files, changed_only=True)
    repo.advance(repo.make_commit(files, [left, right], message))
    if conflict:
        print("Encountered a merge conflict.")
