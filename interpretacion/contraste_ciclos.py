"""Contraste exploratorio de ciclos de cuatro, con ambos grados y los ceros de ley propia fijos.
Uso: python3 contraste_ciclos.py articulos-federales.gexf --salida resultados
Requiere Python 3.10+ y exclusivamente su biblioteca estándar.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import statistics
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

SEEDS = (20261215, 20261216, 20261217, 20261218)
NS = {"g": "http://www.gexf.net/1.2draft"}
GEXF_SHA1 = "2707aff5694effee465d2aa2fe6e503bae53ad41"

def data(path):
    b = path.read_bytes()
    sha = hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()
    if sha != GEXF_SHA1:
        raise ValueError("El GEXF difiere del archivo de este corte")
    g = ET.fromstring(b)
    full = defaultdict(set)
    for e in g.findall(".//g:edge", NS):
        a, b = e.get("source"), e.get("target")
        assert a.startswith("A") and b.startswith("L")
        full[a].add(b)
    rows = sorted(a for a in full if len(full[a]) >= 2)
    targets = sorted(set().union(*(full[a] for a in rows)))
    ci = {d:i for i,d in enumerate(targets)}
    initial = [{ci[d] for d in full[a]} for a in rows]
    forbidden = [ci.get("L"+a[1:].split("_",1)[0],-1) for a in rows]
    assert (len(rows),len(targets),sum(map(len,initial))) == (835,207,2270)
    return initial,forbidden

def cycles(rows):
    pairs = Counter()
    for subset in rows:
        pairs.update(itertools.combinations(sorted(subset),2))
    return sum(n*(n-1)//2 for n in pairs.values())

def simulate(initial,forbidden,seed,samples=250):
    rng=random.Random(seed)
    sets=[set(row) for row in initial]
    edges=[(i,j) for i,row in enumerate(sets) for j in sorted(row)]
    col_degrees=Counter(j for _,j in edges)
    row_degrees=list(map(len,sets))
    m=len(edges)
    def attempt(n):
        accepted=0
        for _ in range(n):
            i,j=rng.randrange(m),rng.randrange(m)
            u,a=edges[i]; v,b=edges[j]
            if u==v or a==b or b==forbidden[u] or a==forbidden[v] or b in sets[u] or a in sets[v]:
                continue
            sets[u].remove(a);sets[u].add(b)
            sets[v].remove(b);sets[v].add(a)
            edges[i]=(u,b);edges[j]=(v,a)
            accepted+=1
        return accepted
    # Mantener los rechazos como pasos de la cadena. Registrar por intentos, no por aceptaciones.
    attempt(50*m)
    result=[]
    for index in range(1,samples+1):
        accepted=attempt(5*m)
        assert list(map(len,sets))==row_degrees
        assert Counter(j for row in sets for j in row)==col_degrees
        assert all(f not in row for f,row in zip(forbidden,sets))
        assert all(j in sets[i] for i,j in edges) and len(set(edges))==m
        result.append(dict(semilla=seed,replica=index,ciclos=cycles(sets),aceptados=accepted,intentos=5*m))
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gexf",type=Path)
    parser.add_argument("--salida",type=Path,default=Path("."))
    args=parser.parse_args()
    args.salida.mkdir(parents=True,exist_ok=True)
    initial,forbidden=data(args.gexf)
    obs=cycles(initial)
    assert obs==5384
    all_rows=[]
    for seed in SEEDS:
        all_rows.extend(simulate(initial,forbidden,seed))
    values=[x["ciclos"] for x in all_rows]
    q=statistics.quantiles(values,n=40,method="inclusive")
    per_seed={str(k): round(statistics.mean(x["ciclos"] for x in all_rows if x["semilla"]==k),3) for k in SEEDS}
    summary=dict(corte="2026-12-15",python=sys.version.split()[0],gexf_git_sha1=GEXF_SHA1,
        articulos=len(initial),destinos=207,incidencias=2270,observado=obs,grafo_inicial="observado en cada cadena",
        cadenas=len(SEEDS),muestras_por_cadena=250,quemado_por_cadena=50*2270,pasos_entre_muestras=5*2270,
        media=statistics.mean(values),desviacion=statistics.stdev(values),minimo=min(values),
        maximo=max(values),percentil_2_5=q[0],percentil_97_5=q[-1],
        medios_por_cadena=per_seed,muestras_iguales_o_mayores=sum(n>=obs for n in values),
        proporcion_aceptada=sum(x["aceptados"] for x in all_rows)/sum(x["intentos"] for x in all_rows),
        notas="Contraste exploratorio de cadenas de intercambios. Percentiles empíricos. No se estima un valor p exacto ni se demuestra mezcla uniforme.")
    with (args.salida/"permutaciones_ambos_grados.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(all_rows[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(all_rows)
    out=json.dumps(summary,ensure_ascii=False,indent=2)+"\n"
    (args.salida/"resumen_contraste.json").write_text(out,encoding="utf8")
    print(out)

if __name__=="__main__":
    main()

