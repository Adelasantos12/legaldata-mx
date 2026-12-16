"""Reproduce las comparaciones descriptivas a partir de los insumos del atlas, sin bibliotecas externas."""
import argparse
import csv
import itertools
import json
import math
import xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from pathlib import Path

G={"g":"http://www.gexf.net/1.2draft"}
def rows(f):
    with f.open(encoding="utf-8-sig",newline="") as z:
        return list(csv.DictReader(z))

def calcular(ins):
    # Las fuentes también se distribuyen juntas en insumos/ del paquete de réplica.
    if (ins / "gephi").is_dir():
        grafo = ins / "gephi" / "articulos-federales.gexf"
        mandatos = ins / "actores" / "mandatos.csv"
        matriz = ins.parent / "matriz_12x12.csv"
    else:
        grafo = ins / "articulos-federales.gexf"
        mandatos = ins / "mandatos.csv"
        matriz = ins / "matriz_12x12.csv"
    leyes={r["id"]:r for r in rows(ins/"medidas_por_ley.csv")}
    sr=rows(ins/"medidas_por_sector.csv")
    original=rows(matriz)
    nombres=[r["sector"] for r in sr]
    graph=ET.parse(grafo)
    sal=defaultdict(set)
    for z in graph.findall(".//g:edge",G):
        ley,art=z.get("source")[1:].split("_",1)
        target=z.get("target")[1:]
        assert ley!=target and ley in leyes and target in leyes
        sal[ley,art].add(target)
    sectores={i:x["sector"] for i,x in leyes.items()}
    total=Counter();mult=Counter();sin_const=Counter();pares=Counter();por_ley=Counter();por_sector=Counter()
    for (k,art),destinos in sal.items():
        for b in destinos:
            key=sectores[k],sectores[b]
            total[key]+=1
            if len(destinos)>=2:mult[key]+=1
            if k!="001" and b!="001":sin_const[key]+=1
        for par in itertools.combinations(sorted(destinos),2):
            pares[par]+=1;por_ley[k,par]+=1;por_sector[sectores[k],par]+=1
    def mezcla(co):
        n=co.total()
        ro=Counter();col=Counter()
        for (a,b),v in co.items():
            ro[a]+=v;col[b]+=v
        diagonal=sum(co[s,s] for s in nombres)
        exp=sum(ro[s]*col[s] for s in nombres)/n**2
        return dict(incidencias=n,internas=diagonal,cruzadas=n-diagonal,fraccion_interna=diagonal/n,
                    fraccion_interna_marginal=exp,diferencia=diagonal/n-exp)
    mezcla_datos={"federal":mezcla(total),"multidestino":mezcla(mult),"sin_constitucion":mezcla(sin_const)}
    for r in original:
        for s in nombres:assert int(r[s])==total[r["sector_origen"],s]
    d=mezcla_datos["federal"]
    assert d["incidencias"]==5626 and d["cruzadas"]==3236
    assert round(mezcla_datos["multidestino"]["diferencia"],8)==round(.26344951386597837,8)
    def ciclos(c):
        return sum(math.comb(n,2) for n in c.values())
    globales,igual_ley,igual_sector=map(ciclos,(pares,por_ley,por_sector))
    assert (globales,igual_ley,igual_sector)==(5384,667,2550)
    coinc=[]
    for u in rows(mandatos):
        dest=sorted(sal.get((u["ley"],u["articulo"]),set()))
        if dest:coinc.append(dict(mandato=u["id"],ley=u["ley"],articulo=u["articulo"],parte=u["parte"],destinos=dest))
    assert {u["mandato"] for u in coinc}=={"M10","M23"}
    internas_superiores=sum(int(r["dentro"])/int(r["incidencias_emitidas"])>int(r["incidencias_recibidas"])/5626 for r in sr)
    assert internas_superiores==12
    return dict(mezcla=mezcla_datos,articulos_citantes=len(sal),articulos_con_un_destino=sum(len(x)==1 for x in sal.values()),
                ciclos=dict(total=globales,misma_ley=igual_ley,distinta_ley_mismo_sector=igual_sector-igual_ley,
                            distinto_sector=globales-igual_sector),
                articulos_que_citan_008_y_153=pares["008","153"],coincidencias_por_articulo=coinc,
                sectores_con_fraccion_interna_mayor_que_el_margen_destino=internas_superiores)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("insumos",type=Path)
    p.add_argument("--salida",type=Path)
    args=p.parse_args()
    texto=json.dumps(calcular(args.insumos),indent=2,ensure_ascii=False)+"\n"
    if args.salida:args.salida.write_text(texto,encoding="utf8")
    else:print(texto)

