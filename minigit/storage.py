from pathlib import Path
from .common import hash_content, REPO_DIR


def store_object(repo_root, content):
    object_hash = hash_content(content)

    object_dir = Path(repo_root) / REPO_DIR / "objects"
    object_path = object_dir / object_hash

    if not object_path.exists():
        object_path.write_bytes(content)

    return object_hash


def read_object(repo_root, object_hash):
    object_path = Path(repo_root) / REPO_DIR / "objects" / object_hash

    if not object_path.exists():
        raise FileNotFoundError("Object not found.")

    return object_path.read_bytes()
