"""Genera lectores HTML con anclas de artículo a partir de los Markdown del corte."""

import argparse
import html
import re
from pathlib import Path


def id_encabezado(etiqueta):
    limpio = re.sub(r"[^\w -]", "", etiqueta.lower())
    return re.sub(r" +", "-", limpio)


def renderizar(archivo):
    contenido = archivo.read_text(encoding="utf-8-sig")
    cabecera, separador, cuerpo = contenido.partition("\n---\n")
    if not cabecera.startswith("---\n") or not separador:
        raise ValueError(f"{archivo.name}: falta el cierre de la cabecera")
    titulo = re.search(r"^# (.+)$", cuerpo, re.MULTILINE)
    if not titulo:
        raise ValueError(f"{archivo.name}: falta el título del ordenamiento")
    introduccion = (
        '<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width, initial-scale=1"><title>' + html.escape(titulo[1]) +
        '</title><style>body{max-width:78ch;margin:2rem auto;padding:0 1rem;color:#17333a;'
        'font:1rem/1.55 system-ui}a{color:#066456}pre{font:inherit;white-space:pre-wrap;'
        'overflow-wrap:anywhere}h1,h2{font-family:Georgia,serif;line-height:1.25}'
        'h2:target{background:#e0f2ea}small{color:#47665c}h2{scroll-margin-top:.7em}'
        '</style><main><p><a href="../boveda/2026-12-15/' + html.escape(archivo.name, quote=True) +
        '" download>Markdown íntegro del corte</a></p>'
    )
    salida = [introduccion]
    bloque = []
    usados = set()

    def cerrar_bloque():
        texto = "\n".join(bloque).strip()
        if texto:
            salida.append("<pre>" + html.escape(texto) + "</pre>")
        bloque.clear()

    for linea in cuerpo.splitlines():
        if linea.startswith("<!--"):
            if linea.startswith("<!-- Página PDF "):
                cerrar_bloque()
                pagina = linea.removeprefix("<!-- ").removesuffix(" -->")
                salida.append("<small>" + html.escape(pagina) + "</small>")
            continue
        if linea.startswith(("~~~", "```")):
            continue
        encabezado = re.fullmatch(r"(#{1,6})\s+(.+)", linea)
        if not encabezado:
            bloque.append(linea)
            continue
        cerrar_bloque()
        nivel, etiqueta = len(encabezado[1]), encabezado[2]
        base = id_encabezado(etiqueta)
        ancla, repeticion = base, 0
        while ancla in usados:
            repeticion += 1
            ancla = f"{base}-{repeticion}"
        usados.add(ancla)
        salida.append(f'<h{nivel} id="{html.escape(ancla, quote=True)}">{html.escape(etiqueta)}</h{nivel}>')
    cerrar_bloque()
    salida.append("</main></html>")
    return "\n".join(salida)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boveda", type=Path, default=Path(__file__).resolve().parents[3] / "boveda" / "2026-12-15")
    parser.add_argument("--salida", type=Path, required=True, help="Directorio de lectores HTML")
    args = parser.parse_args()
    fuentes = sorted(args.boveda.glob("*.md"))
    if not fuentes:
        parser.error(f"No se encontraron Markdown en {args.boveda}")
    args.salida.mkdir(parents=True, exist_ok=True)
    for fuente in fuentes:
        destino = args.salida / fuente.with_suffix(".html").name
        destino.write_text(renderizar(fuente), encoding="utf-8")
    print(f"{len(fuentes)} lectores generados en {args.salida}")
