from pathlib import Path
from .common import REPO_DIR


def init_repository(path=None):
    if path is None:
        path = Path.cwd()
    else:
        path = Path(path).resolve()

    repo_path = path / REPO_DIR

    if repo_path.exists():
        print("Repository already exists.")
        return

    (repo_path / "objects").mkdir(parents=True)
    (repo_path / "refs" / "heads").mkdir(parents=True)

    (repo_path / "HEAD").write_text("ref: refs/heads/main\n")

    (repo_path / "refs" / "heads" / "main").write_text("")

    (repo_path / "index.json").write_text("{}")

    print(f"Initialized empty MiniGit repository in {repo_path}")
