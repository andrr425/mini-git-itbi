import os
from common import (find_repo_root, hash_content, list_working_files,
                    read_index, read_commit, get_head_branch,
                    get_branch_commit)


def diff_dicts(nou, vechi):
    adaugat = sorted(k for k in nou if k not in vechi)
    sters = sorted(k for k in vechi if k not in nou)
    modificat = sorted(k for k in nou if k in vechi and nou[k] != vechi[k])
    return adaugat, modificat, sters


def get_working_hashes(root):
    result = {}
    for path in list_working_files():
        with open(os.path.join(root, path), "rb") as f:
            result[path] = hash_content(f.read())
    return result


def get_head_files(branch):
    h = get_branch_commit(branch)
    if not h:
        return {}
    return read_commit(h)["files"]


def compute_status():
    root = find_repo_root()
    branch = get_head_branch()
    working = get_working_hashes(root)
    index = read_index()
    head = get_head_files(branch)

    new, mod, deleted = diff_dicts(index, head)
    staged = {"new": new, "modified": mod, "deleted": deleted}

    unstaged = {
        "modified": sorted(k for k in index
                           if k in working and working[k] != index[k]),
        "deleted": sorted(k for k in index if k not in working),
    }

    untracked = sorted(k for k in working if k not in index and k not in head)

    return {"branch": branch,
            "has_commits": get_branch_commit(branch) is not None,
            "staged": staged, "unstaged": unstaged, "untracked": untracked}


def print_status(s):
    print("On branch " + s["branch"])
    if not s["has_commits"]:
        print("No commits yet")
    print()

    st, un = s["staged"], s["unstaged"]
    clean = True

    if st["new"] or st["modified"] or st["deleted"]:
        clean = False
        print("Changes to be committed:")
        for p in st["new"]:
            print("    new file:   " + p)
        for p in st["modified"]:
            print("    modified:   " + p)
        for p in st["deleted"]:
            print("    deleted:    " + p)
        print()

    if un["modified"] or un["deleted"]:
        clean = False
        print("Changes not staged for commit:")
        for p in un["modified"]:
            print("    modified:   " + p)
        for p in un["deleted"]:
            print("    deleted:    " + p)
        print()

    if s["untracked"]:
        clean = False
        print("Untracked files:")
        for p in s["untracked"]:
            print("    " + p)
        print()

    if clean:
        print("nothing to commit, working tree clean")


def cmd_status(args=None):
    print_status(compute_status())
