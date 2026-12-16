"""Comparación de menciones nominales en las siete leyes presentes en ambas bóvedas."""
import argparse
import hashlib
import itertools
from collections import Counter
from pathlib import Path

from catalogo import BASE, CDPD, get_catalog, writecsv
from medir import edges_for, labels
from segmentar import readtable, segments


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('boveda_junio', type=Path)
    folder = parser.parse_args().boveda_junio
    destino = BASE / 'auditoria'
    book = {r['id']:r for r in readtable(BASE/'datos/sectores.csv')}
    trie, _ = labels(get_catalog())
    evidencia, inventario = [], []
    for ley in sorted(CDPD):
        path = folder / book[ley]['archivo_junio']
        data = path.read_bytes()
        arts, incidencias, frontera = segments(data.decode('utf-8-sig'), True, ley)
        assert arts and frontera
        inventario.append(dict(id=ley, archivo=path.name, sha256=hashlib.sha256(data).hexdigest(),
                               articulos_detectados=len(arts),rotulos_repetidos=len(incidencias),frontera=frontera))
        for a in arts:
            for e in edges_for(a, trie):
                if e['decision']=='aceptada' and e['ley_destino'] in CDPD:
                    evidencia.append(e)
    dic=readtable(BASE/'resultados/diciembre/evidencia_CDPD.csv')
    a=Counter((r['ley_origen'],r['ley_destino']) for r in evidencia)
    b=Counter((r['ley_origen'],r['ley_destino']) for r in dic)
    todas=[dict(origen=o,destino=d,menciones_junio=a[o,d],menciones_diciembre=b[o,d],diferencia=b[o,d]-a[o,d])
           for o,d in itertools.permutations(sorted(CDPD),2)]
    writecsv(destino/'cdpd_comparacion_junio_diciembre.csv',todas)
    writecsv(destino/'cdpd_fuentes_junio.csv',inventario)
    writecsv(destino/'cdpd_evidencia_junio.csv',evidencia)
    print('Menciones y pares de junio',sum(a.values()),len({tuple(sorted(x)) for x in a}),'; diciembre',sum(b.values()),len({tuple(sorted(x)) for x in b}))
    print('Cambios direccionales',[(r['origen'],r['destino'],r['diferencia']) for r in todas if r['diferencia']])


if __name__=='__main__':
    main()
