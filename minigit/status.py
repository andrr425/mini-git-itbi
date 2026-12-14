import json
from pathlib import Path

from .common import REPO_DIR, hash_content
from .index import load_index


def diff_dicts(nou, vechi):
    adaugat = sorted(k for k in nou if k not in vechi)
    sters = sorted(k for k in vechi if k not in nou)
    modificat = sorted(k for k in nou if k in vechi and nou[k] != vechi[k])
    return adaugat, modificat, sters


def list_working_files(repo_root):
    repo_root = Path(repo_root)
    result = []
    for path in repo_root.rglob("*"):
        relative = path.relative_to(repo_root)
        if REPO_DIR in relative.parts:
            continue
        if path.is_file():
            result.append(relative.as_posix())
    return sorted(result)


def get_working_hashes(repo_root):
    repo_root = Path(repo_root)
    result = {}
    for relative in list_working_files(repo_root):
        result[relative] = hash_content((repo_root / relative).read_bytes())
    return result


def get_head_branch(repo_root):
    head = (Path(repo_root) / REPO_DIR / "HEAD").read_text().strip()
    return head.replace("ref: refs/heads/", "")


def get_branch_commit(repo_root, branch):
    path = Path(repo_root) / REPO_DIR / "refs" / "heads" / branch
    if not path.exists():
        return None
    value = path.read_text().strip()
    return value or None


def get_commit_files(repo_root, commit_hash):
    path = Path(repo_root) / REPO_DIR / "commits" / commit_hash
    with open(path, "r") as file:
        return json.load(file)["files"]


def compute_status(repo_root):
    branch = get_head_branch(repo_root)
    commit_hash = get_branch_commit(repo_root, branch)
    head = get_commit_files(repo_root, commit_hash) if commit_hash else {}
    index = {k: v for k, v in load_index(repo_root).items() if v is not None}
    working = get_working_hashes(repo_root)

    new, modified, deleted = diff_dicts(index, head)
    staged = {"new": new, "modified": modified, "deleted": deleted}

    unstaged = {
        "modified": sorted(k for k in index
                           if k in working and working[k] != index[k]),
        "deleted": sorted(k for k in index if k not in working),
    }

    untracked = sorted(k for k in working if k not in index and k not in head)

    return {
        "branch": branch,
        "has_commits": commit_hash is not None,
        "staged": staged,
        "unstaged": unstaged,
        "untracked": untracked,
    }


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


def show_status(repo_root):
    print_status(compute_status(repo_root))
