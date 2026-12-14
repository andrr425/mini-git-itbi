import json
import time
from pathlib import Path
from stocare import salveaza_obiect, citeste_obiect

REPO = Path(".minigit")

def fisier_ramura():
    ramura = (REPO / "HEAD").read_text().strip()
    return REPO / "branches" / ramura

def ultimul_commit():
    if fisier_ramura().exists():
        return fisier_ramura().read_text().strip()
    return ""

def commit(mesaj):
    index = json.loads((REPO / "index").read_text())
    parinte = ultimul_commit()
    vechi = {}
    if parinte:
        vechi = json.loads(citeste_obiect(parinte))["fisiere"]
    if index == vechi:
        print("Nimic de salvat.")
        return
    date = {"parinte": parinte, "mesaj": mesaj,
            "timp": time.ctime(), "fisiere": index}
    h = salveaza_obiect(json.dumps(date).encode())
    fisier_ramura().write_text(h)
    print("Commit creat:", h[:8])

def log():
    h = ultimul_commit()
    while h:
        c = json.loads(citeste_obiect(h))
        print(h[:8], c["timp"], c["mesaj"])
        h = c["parinte"]
