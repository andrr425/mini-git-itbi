import json
import time
from pathlib import Path
from .common import REPO_DIR
from .storage import store_object, read_object

def fisier_ramura(repo_root):
    repo = Path(repo_root) / REPO_DIR
    head = (repo / "HEAD").read_text().strip()
    return repo / head.removeprefix("ref: ")

def ultimul_commit(repo_root):
    if fisier_ramura(repo_root).exists():
        return fisier_ramura(repo_root).read_text().strip()
    return ""

def commit(repo_root, mesaj):
    cale_index = Path(repo_root) / REPO_DIR / "index.json"
    index = json.loads(cale_index.read_text())
    fisiere = {nume: h for nume, h in index.items() if h is not None}
    parinte = ultimul_commit(repo_root)
    vechi = {}
    if parinte:
        vechi = json.loads(read_object(repo_root, parinte))["fisiere"]
    if fisiere == vechi:
        print("Nimic de salvat.")
        return
    date = {"parinte": parinte, "mesaj": mesaj,
            "timp": time.ctime(), "fisiere": fisiere}
    h = store_object(repo_root, json.dumps(date).encode())
    fisier_ramura(repo_root).write_text(h)
    print("Commit creat:", h[:8])

def log(repo_root):
    h = ultimul_commit(repo_root)
    while h:
        c = json.loads(read_object(repo_root, h))
        print(h[:8], c["timp"], c["mesaj"])
        h = c["parinte"]
