import json
import os
import shutil
import sys


def get_paths(base_dir):
    repo = os.path.join(base_dir, ".minigit")
    return {
        "head": os.path.join(repo, "HEAD"),
        "refs": os.path.join(repo, "refs", "heads"),
        "commits": os.path.join(repo, "commits"),
        "objects": os.path.join(repo, "objects"),
        "index": os.path.join(repo, "index.json"),
    }


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_commit_files(commits_dir, commit_id):
    if not commit_id:
        return {}
    path = os.path.join(commits_dir, f"{commit_id}.json")
    if not os.path.exists(path):
        return {}
    return read_json(path, {}).get("files", {})


def get_disk_files(base_dir):
    files = {}
    for root, dirs, filenames in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d != ".minigit"]
        for name in filenames:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, base_dir)
            with open(full, "rb") as f:
                files[rel] = f.read()
    return files


def branch_cmd(base_dir, name):
    p = get_paths(base_dir)
    target_ref = os.path.join(p["refs"], name)
    if os.path.exists(target_ref):
        print(f"Ramura '{name}' exista deja.")
        return

    current_ref = read_text(p["head"])
    current_branch = current_ref.replace("refs/heads/", "", 1)
    current_ref_path = os.path.join(p["refs"], current_branch)
    commit_id = read_text(current_ref_path) if os.path.exists(current_ref_path) else ""

    if not commit_id:
        print("Nu exista niciun commit pe ramura curenta.")
        return

    write_text(target_ref, commit_id)
    print(f"Am creat ramura '{name}' la commit-ul '{commit_id}'.")


def switch_cmd(base_dir, target_branch):
    p = get_paths(base_dir)
    target_ref = os.path.join(p["refs"], target_branch)
    if not os.path.exists(target_ref):
        print(f"Ramura '{target_branch}' nu exista.")
        return

    current_branch = read_text(p["head"]).replace("refs/heads/", "", 1)
    if current_branch == target_branch:
        print(f"Esti deja pe ramura '{target_branch}'.")
        return

    head_commit = read_text(os.path.join(p["refs"], current_branch))
    target_commit = read_text(target_ref)

    head_files = get_commit_files(p["commits"], head_commit)
    target_files = get_commit_files(p["commits"], target_commit)
    index_data = read_json(p["index"], {})
    disk_files = get_disk_files(base_dir)

    known = set(head_files) | set(index_data)

    # 1. Nu suprascriem fisiere noi (neurmarite) care exista si pe ramura tinta
    for rel in disk_files:
        if rel not in known and rel in target_files:
            print(f"Refuzat: fisierul neurmarit '{rel}' ar fi suprascris.")
            return

    # 2. Nu suprascriem fisiere modificate local daca ramura tinta le schimba
    for rel in set(head_files) | set(target_files) | set(index_data):
        h_hash = head_files.get(rel)
        t_hash = target_files.get(rel)
        if h_hash == t_hash:
            continue

        obj_path = os.path.join(p["objects"], h_hash) if h_hash else None
        h_bytes = open(obj_path, "rb").read() if (obj_path and os.path.exists(obj_path)) else None

        modified_on_disk = (rel in disk_files and disk_files[rel] != h_bytes) or (
            rel not in disk_files and h_hash is not None
        )
        modified_in_index = rel in index_data and index_data[rel] != h_hash

        if modified_on_disk or modified_in_index:
            print(f"Refuzat: ai modificari locale in '{rel}'.")
            return

    # 3. Stergem fisierele vechi care nu sunt pe ramura tinta
    for rel in head_files:
        if rel not in target_files:
            full = os.path.join(base_dir, rel)
            if os.path.exists(full):
                os.remove(full)

    # 4. Punem pe disc fisierele de pe ramura tinta
    for rel, file_hash in target_files.items():
        obj_path = os.path.join(p["objects"], file_hash)
        full = os.path.join(base_dir, rel)
        os.makedirs(os.path.dirname(full) or base_dir, exist_ok=True)
        shutil.copyfile(obj_path, full)

    # 5. Actualizam indexul si HEAD
    write_json(p["index"], dict(target_files))
    write_text(p["head"], f"refs/heads/{target_branch}")
    print(f"Ai trecut pe ramura '{target_branch}'.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Folosire: python branches.py branch <nume> | python branches.py switch <nume>")
        sys.exit(1)

    cmd = sys.argv[1]
    name = sys.argv[2]
    folder = "test_lab"

    if cmd == "branch":
        branch_cmd(folder, name)
    elif cmd == "switch":
        switch_cmd(folder, name)
    else:
        print("Comanda gresita.")
