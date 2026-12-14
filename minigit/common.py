import hashlib
from pathlib import Path

REPO_DIR = ".minigit"


def hash_content(content):
    return hashlib.sha256(content).hexdigest()


def find_repo_root(start_path=None):
    if start_path is None:
        start_path = Path.cwd()

    current = Path(start_path).resolve()

    while True:
        if (current / REPO_DIR).is_dir():
            return current

        if current.parent == current:
            return None

        current = current.parentimport hashlib
from pathlib import Path

REPO_DIR = ".minigit"


def hash_content(content):
    return hashlib.sha256(content).hexdigest()


def find_repo_root(start_path=None):
    if start_path is None:
        start_path = Path.cwd()

    current = Path(start_path).resolve()

    while True:
        if (current / REPO_DIR).is_dir():
            return current

        if current.parent == current:
            return None

        current = current.parent

