import json
import os
from pathlib import Path

from .common import REPO_DIR, hash_content
from .index import load_index, save_index
from .storage import read_object


def get_current_branch(repo_root):
    head = (Path(repo_root) / REPO_DIR / "HEAD").read_text().strip()
    return head.replace("ref: refs/heads/", "", 1)


def get_branch_commit(repo_root, branch):
    ref = Path(repo_root) / REPO_DIR / "refs" / "heads" / branch
    if not ref.exists():
        return None
    return ref.read_text().strip()


def get_commit_files(repo_root, commit_id):
    if not commit_id:
        return {}
    return json.loads(read_object(repo_root, commit_id))["fisiere"]


def get_disk_hash(repo_root, rel):
    full = Path(repo_root) / rel
    if not full.is_file():
        return None
    return hash_content(full.read_bytes())


def branch_cmd(repo_root, name):
    refs = Path(repo_root) / REPO_DIR / "refs" / "heads"
    if not name or "/" in name or name.startswith("."):
        print(f"Nume de ramura invalid: '{name}'.")
        return
    if (refs / name).exists():
        print(f"Ramura '{name}' exista deja.")
        return

    commit_id = get_branch_commit(repo_root, get_current_branch(repo_root))
    if not commit_id:
        print("Nu exista niciun commit pe ramura curenta.")
        return

    (refs / name).write_text(commit_id)
    print(f"Am creat ramura '{name}' la commit-ul '{commit_id[:8]}'.")


def switch_cmd(repo_root, target_branch):
    repo_root = Path(repo_root)
    target_commit = get_branch_commit(repo_root, target_branch)
    if target_commit is None:
        print(f"Ramura '{target_branch}' nu exista.")
        return

    current_branch = get_current_branch(repo_root)
    if current_branch == target_branch:
        print(f"Esti deja pe ramura '{target_branch}'.")
        return

    head_files = get_commit_files(repo_root, get_branch_commit(repo_root, current_branch))
    target_files = get_commit_files(repo_root, target_commit)
    index = load_index(repo_root)

    # Fisierele pe care schimbarea ramurii le-ar atinge:
    # cele care difera intre commit-ul curent si cel de pe ramura tinta.
    changed = sorted(rel for rel in set(head_files) | set(target_files)
                     if head_files.get(rel) != target_files.get(rel))

    for rel in changed:
        # 1. Modificari pregatite cu add (indexul difera de ultimul commit)
        if index.get(rel) != head_files.get(rel):
            print(f"Refuzat: ai modificari locale in '{rel}'.")
            return
        # 2. Modificari nepregatite (fisierul de pe disc difera de commit)
        if rel in head_files and get_disk_hash(repo_root, rel) != head_files[rel]:
            print(f"Refuzat: ai modificari locale in '{rel}'.")
            return
        # 3. Fisier neurmarit care ar fi suprascris de ramura tinta
        if rel not in head_files and (repo_root / rel).exists():
            print(f"Refuzat: fisierul neurmarit '{rel}' ar fi suprascris.")
            return

    # 4. Stergem fisierele care nu exista pe ramura tinta
    for rel in changed:
        if rel not in target_files:
            os.remove(repo_root / rel)
            index.pop(rel, None)
            # stergem si directoarele ramase goale
            parent = (repo_root / rel).parent
            while parent != repo_root and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent

    # 5. Scriem pe disc fisierele de pe ramura tinta
    for rel in changed:
        if rel in target_files:
            full = repo_root / rel
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_bytes(read_object(repo_root, target_files[rel]))
            index[rel] = target_files[rel]

    # 6. Actualizam indexul si HEAD
    save_index(repo_root, index)
    (repo_root / REPO_DIR / "HEAD").write_text(f"ref: refs/heads/{target_branch}\n")
    print(f"Ai trecut pe ramura '{target_branch}'.")
