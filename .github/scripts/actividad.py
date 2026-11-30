"""Rellena la sección «Actividad reciente» del README con los repos públicos más recientes."""
import json, os, re, urllib.request, urllib.error
from datetime import datetime

USER = "ZaperMaster"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise

def fecha(iso):
    d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return f"{d.day} {MESES[d.month - 1]} {d.year}"

repos = [r for r in api(f"/users/{USER}/repos?sort=pushed&per_page=30&type=owner")
         if not r["fork"] and not r["archived"] and r["name"] != USER][:6]

filas = ["| Proyecto | Última versión | Último cambio |", "|---|---|---|"]
for r in repos:
    rel = api(f"/repos/{USER}/{r['name']}/releases/latest")
    version = f"[{rel['tag_name']}]({rel['html_url']}) · {fecha(rel['published_at'])}" if rel else "—"
    commits = api(f"/repos/{USER}/{r['name']}/commits?per_page=15") or []
    commits = [c for c in commits if not ((c.get("author") or {}).get("login") or "").endswith("[bot]")]
    if commits:
        msg = commits[0]["commit"]["message"].splitlines()[0].replace("|", "/")
        msg = msg if len(msg) <= 60 else msg[:57] + "…"
        cambio = f"{msg} <sub>({fecha(commits[0]['commit']['committer']['date'])})</sub>"
    else:
        cambio = "—"
    filas.append(f"| [**{r['name']}**]({r['html_url']}) | {version} | {cambio} |")

contenido = "\n".join(filas) + "\n\n<sub>Se actualiza automáticamente cada día.</sub>"
p = "README.md"
s = open(p, encoding="utf-8").read()
nuevo = re.sub(r"(<!-- ACTIVIDAD:INICIO -->).*?(<!-- ACTIVIDAD:FIN -->)",
               lambda m: f"{m.group(1)}\n{contenido}\n{m.group(2)}", s, flags=re.S)
open(p, "w", encoding="utf-8", newline="\n").write(nuevo)
