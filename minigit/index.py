import json
from pathlib import Path
from .common import REPO_DIR
from .storage import store_object


def load_index(repo_root):
    index_path = Path(repo_root) / REPO_DIR / "index.json"

    with open(index_path, "r") as file:
        return json.load(file)


def save_index(repo_root, index):
    index_path = Path(repo_root) / REPO_DIR / "index.json"

    with open(index_path, "w") as file:
        json.dump(index, file, indent=4)


def add_file(repo_root, file_path):
    repo_root = Path(repo_root).resolve()
    file_path = Path(file_path).resolve()

    try:
        relative_path = file_path.relative_to(repo_root).as_posix()
    except ValueError:
        print("File is outside the repository.")
        return

    index = load_index(repo_root)

    if file_path.is_file():
        content = file_path.read_bytes()
        index[relative_path] = store_object(repo_root, content)
        save_index(repo_root, index)
        print(f"Added {relative_path}")
    elif index.get(relative_path) is not None:
        # fisierul era urmarit, dar a fost sters: inregistram stergerea
        index[relative_path] = None
        save_index(repo_root, index)
        print(f"Staged deletion of {relative_path}")
    else:
        print("File not found.")


def remove_file(repo_root, file_path):
    repo_root = Path(repo_root).resolve()
    file_path = Path(file_path).resolve()

    try:
        relative_path = str(file_path.relative_to(repo_root))
    except ValueError:
        print("File is outside the repository.")
        return

    if file_path.exists():
        print("File still exists.")
        return

    index = load_index(repo_root)
    index[relative_path] = None

    save_index(repo_root, index)

    print(f"Staged deletion of {relative_path}")
