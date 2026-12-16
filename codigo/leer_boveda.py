"""Restituir el texto paginado de los Markdown depositados y verificar el articulado recuperado."""
import argparse
import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path

from catalogo import BASE, writecsv
from medir import get_text
from segmentar import readtable, segments


def restore(md):
    pieces=re.split(r'(?m)^<!-- Página PDF (\d+) -->\s*$', md)
    pages=[]
    for text in pieces[2::2]:
        rec=[]
        lines=text.splitlines()
        for i,ln in enumerate(lines):
            encabezado=ln.startswith('## ') and i+1<len(lines) and lines[i+1].startswith('<!-- Rótulo PDF: ')
            if ln in ('```','```text') or encabezado:
                continue
            if ln.startswith('<!-- Rótulo PDF: ') or ln.startswith('<!-- Membrete PDF: '):
                ln=html.unescape(ln.split(': ',1)[1][:-4])
            elif ln.startswith('## '):
                ln=ln[3:]
            rec.append(ln)
        pages.append('\n'.join(rec))
    return '\f'.join(pages)+'\f'


def canon(a):
    text=' '.join(get_text(a)[0].split())
    return hashlib.sha256(text.encode()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--salida',type=Path,help='Directorio nuevo para los textos restituidos. Conservan la página y tienen nueva numeración de líneas.')
    parser.add_argument('--comprobar',action='store_true',help='Comparar con el articulado obtenido directamente de las fuentes.')
    opts=parser.parse_args()
    if not opts.salida and not opts.comprobar:
        parser.error('Indique --salida o --comprobar.')
    if opts.salida: opts.salida.mkdir(parents=True,exist_ok=False)
    expected={}
    if opts.comprobar:
        with (BASE/'resultados/diciembre/articulado.jsonl').open() as f:
            for ln in f:
                a=json.loads(ln)
                expected[a['id']]=canon(a)
    controls=[]
    for r in readtable(BASE/'datos/manifiesto_markdown.csv'):
        restored=restore((BASE/r['archivo']).read_text())
        if opts.salida:(opts.salida/(r['id']+'.txt')).write_text(restored)
        if opts.comprobar:
            group,issues,_=segments(restored,False,r['id'])
            passed=sum(expected.get(a['id'])==canon(a) for a in group)
            controls.append(dict(id=r['id'],articulos_desde_md=len(group),articulos_con_mismo_texto=passed,rotulos_repetidos=len(issues)))
    if opts.comprobar:
        writecsv(BASE/'auditoria/equivalencia_md_por_instrumento.csv',controls)
        n=sum(r['articulos_desde_md'] for r in controls);ok=sum(r['articulos_con_mismo_texto'] for r in controls)
        print('Artículos con texto idéntico tras normalizar espacios:',ok,'/',len(expected),'(detectados desde Markdown:',n,')')
        print('Diferencias',[(r['id'],r['articulos_desde_md']-r['articulos_con_mismo_texto']) for r in controls if r['articulos_desde_md']!=r['articulos_con_mismo_texto']])
        if not (n==ok==len(expected)):raise SystemExit(1)


if __name__=='__main__':
    main()
