"""Prépare docs/ pour GitHub Pages (https://<compte>.github.io/oriel/).

    python3 -E build.py && python3 -E deploy.py

public/ reste la version locale (liens depuis la racine, serve.py). docs/ en est une
copie où chaque lien est préfixé par /oriel, avec noindex et robots.txt.
"""
import re
import shutil
from pathlib import Path

BASE = "/oriel"
ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "public", ROOT / "docs"
TOP = "assets|img|maisons|experiences|philosophie|journal|reserver|credits|404"
PATH = re.compile(r'(?<=["\'(\s,])/(?=(?:%s)[/.])' % TOP)
ROOTLINK = re.compile(r'(href=)"/"')
TEXT = {".html", ".css", ".js", ".svg", ".json", ".xml", ".txt", ".webmanifest"}

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
n = 0
for f in OUT.rglob("*"):
    if f.suffix not in TEXT or not f.is_file():
        continue
    s = f.read_text(encoding="utf-8")
    t = PATH.sub(BASE + "/", s)
    t = ROOTLINK.sub(r'\1"%s/"' % BASE, t)
    if f.suffix == ".html":
        t = t.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
    if t != s:
        f.write_text(t, encoding="utf-8")
        n += 1
(OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
(OUT / ".nojekyll").write_text("")
print(f"docs/ prêt : {n} fichiers réécrits, base {BASE}/")
