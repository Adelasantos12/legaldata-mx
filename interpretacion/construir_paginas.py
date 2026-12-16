"""Renderiza el estudio desde sus Markdown y la matriz del corte. Requiere marked 17.0.5 en PATH."""
import argparse
import csv
import html
import posixpath
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import quote, urlsplit

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/Adelasantos12/legaldata-mx"
DATA_COMMIT = "9027d1b0f5f1aec0a2bbb42e06958aed19091f22"
STUDY = "mediciones/2026-12-15/atlas/interpretacion"
CODES = ["AP", "DS", "EC", "ED", "HF", "IT", "JU", "MA", "RI", "SA", "SD", "TR"]
BANDS = ["0", "más de 0 y menos de 5", "5 a menos de 15", "15 a menos de 30", "30 a menos de 50", "50 o más"]


def matrix_html(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        names = reader.fieldnames[1:]
        rows = list(reader)
    assert len(names) == len(rows) == len(CODES) and [r["sector_origen"] for r in rows] == names
    def options(chosen):
        return "".join(f'<option value="{i}"{" selected" if i == chosen else ""}>{html.escape(name)}</option>'
                       for i, name in enumerate(names))
    head = "".join(f'<th scope="col"><abbr title="{html.escape(name)}">{key}</abbr></th>'
                   for key, name in zip(CODES, names))
    body = []
    for i, row in enumerate(rows):
        values = [int(row[n]) for n in names]
        total = sum(values)
        cells = []
        for j, n in enumerate(values):
            pct = n * 100 / total
            band = 0 if not n else 1 + sum(pct >= lim for lim in (5, 15, 30, 50))
            diag = " diag" if i == j else ""
            tip = html.escape(f"{names[i]} → {names[j]} · {n} ({pct:.1f} % de la fila)")
            cells.append(f'<td class="b{band}{diag}" data-columna="{j}" data-n="{n}" title="{tip}">{n:,}</td>')
        body.append(f'<tr data-fila="{i}"><th scope="row"><abbr title="{html.escape(names[i])}">{CODES[i]}</abbr></th>{"".join(cells)}</tr>')
    glossary = "".join(f"<li><b>{k}</b> · {html.escape(n)}</li>" for k, n in zip(CODES, names))
    scale = "".join(f'<span><i class="b{i}"></i>{tx}</span>' for i, tx in enumerate(BANDS))
    return f'''<section class="matrix" data-matriz aria-labelledby="titulo-matriz">
<h3 id="titulo-matriz">¿A qué materias remite cada sector?</h3>
<p>Las filas corresponden al artículo que cita y las columnas al ordenamiento citado. El número cuenta incidencias. El color indica su porcentaje dentro de la fila.</p>
<div class="selectors" hidden><label>Materia de origen<select id="sector-origen">{options(6)}</select></label><label>Materia de destino<select id="sector-destino">{options(0)}</select></label></div>
<div class="readout" role="status" aria-live="polite">Justicia y sistema penal remite a Administración pública en 296 incidencias. En sentido inverso hay 45.</div>
<div class="tablewrap" role="region" aria-label="Matriz de doce sectores, desplazable horizontalmente" tabindex="0"><table class="heat"><thead><tr><th scope="col">Origen ↓<br>Destino →</th>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>
<div class="scale" aria-label="Porcentaje de las incidencias emitidas"><b>% de la fila</b>{scale}</div>
<details><summary>Denominaciones de los doce sectores</summary><ul>{glossary}</ul></details></section>'''


def public_link(href, portatil):
    fuente = f"{REPO}/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15/"
    if href.startswith(fuente):
        nombre, _, ancla = href[len(fuente):].partition("#")
        raiz = "../" if portatil else "https://adelasantos12.github.io/legaldata-mx/"
        if nombre.endswith(".md") and ancla:
            return f"{raiz}lectura/{nombre[:-3]}.html#{ancla}"

    direct = {"README.md": "index.html", "METODOLOGIA.md": "metodologia.html"}
    if href in direct:
        return direct[href]
    if href.startswith("../"):
        path = posixpath.normpath(posixpath.join(STUDY, href))
        section = "blob" if Path(path).suffix else "tree"
        return f"{REPO}/{section}/{DATA_COMMIT}/{quote(path, safe='/')}"
    if href.endswith(".py") and not urlsplit(href).scheme:
        return f"{REPO}/blob/main/{STUDY}/{href}"
    return href


def slug(title):
    normalized = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")


def render(markdown, title, target, marked, matrix, portatil):
    result = subprocess.run([marked, str(HERE / markdown)], text=True, capture_output=True, check=True).stdout
    result = re.sub(r'href="([^"]+)"', lambda m: f'href="{public_link(m[1], portatil)}"', result)
    result = re.sub(r'<h2>([^<]+)</h2>', lambda m: f'<h2 id="{slug(m[1])}">{m[1]}</h2>', result)
    result = result.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    if markdown == "README.md":
        assert "<!-- MATRIZ_SECTORIAL -->" in result
        result = result.replace("<!-- MATRIZ_SECTORIAL -->", matrix)
    inicio = "../red_federal.html" if portatil else "../index.html"
    nav = [(inicio, "Remisiones"), ("../actores/index.html", "Actores y responsabilidades"),
           ("index.html", "Lectura teórica"), ("metodologia.html", "Metodología y algoritmo")]
    links = "".join(f'<a href="{url}"' + (' aria-current="page"' if target == url else '') + f'>{label}</a>'
                    for url, label in nav)
    script = '<script src="sectores.js" defer></script>' if markdown == 'README.md' else ''
    doc = f'''<!doctype html>
<html lang="es-MX"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · NormTrace</title><link rel="stylesheet" href="estudio.css">
{script}</head><body>
<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="sitehead"><div><span class="word">NormTrace</span><span class="date">México federal · 15 de diciembre de 2026</span></div>
<nav aria-label="Secciones del atlas">{links}</nav></header><main id="contenido">{result}</main>
<footer>NormTrace · Investigación de Adela Santos · <a href="{REPO}/tree/main/{STUDY}">Fuentes, datos y código de este estudio</a></footer></body></html>'''
    (HERE / target).write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--marked", default="marked", help="Ejecutable de la CLI de marked")
    parser.add_argument("--portatil", action="store_true", help="Usa el lector y la matriz de la descarga sin conexión")
    args = parser.parse_args()
    datos = HERE.parent if args.portatil else HERE.parent.parent
    matrix = matrix_html(datos / "matriz_12x12.csv")
    render("README.md", "Lectura teórica de la red", "index.html", args.marked, matrix, args.portatil)
    render("METODOLOGIA.md", "Metodología, algoritmo y reproducción", "metodologia.html", args.marked, matrix, args.portatil)

