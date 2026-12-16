"""Resumir la red bipartita y escribir un GraphML intercambiable por macromateria de origen."""
import argparse
import csv
import itertools
import json
import math
import xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from pathlib import Path
from catalogo import BASE,CDPD,writecsv
from segmentar import readtable

SEL={"seleccionado","transición gradual"}
def div(a,b):return a/b if b else None

def graphml(path,edges,nodes):
    ns="http://graphml.graphdrawing.org/xmlns";ET.register_namespace("",ns)
    root=ET.Element("graphml",xmlns=ns)
    for key,on,name,ty in [("tipo","node","tipo","string"),("nombre","node","nombre","string"),("sector","node","sector","string"),("ley","node","id_ley","string"),("peso","edge","menciones","int")]:
        ET.SubElement(root,"key",id=key,attrib={"for":on,"attr.name":name,"attr.type":ty})
    g=ET.SubElement(root,"graph",edgedefault="directed")
    def add(id,typ,name,sector,law):
        n=ET.SubElement(g,"node",id=id)
        for key,v in (("tipo",typ),("nombre",name),("sector",sector),("ley",law)):
            ET.SubElement(n,"data",key=key).text=v
    for t in sorted({e["ley_destino"] for e in edges}):
        add("N"+t,"ordenamiento citado",nodes[t]["titulo"],nodes[t]["sector"],t)
    arts={e["id_articulo"]:(e["ley_origen"],e["articulo"]) for e in edges}
    for a,(k,num) in sorted(arts.items()):
        add("A"+a,"artículo citante",nodes[k]["titulo"]+" · art. "+num,nodes[k]["sector"],k)
    for e in edges:
        ed=ET.SubElement(g,"edge",source="A"+e["id_articulo"],target="N"+e["ley_destino"])
        ET.SubElement(ed,"data",key="peso").text=str(e["menciones"])
    ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)

def metrics(edges,ids,nodes):
    d=defaultdict(set)
    intra=m=0
    for e in edges:
        d[e["id_articulo"]].add(e["ley_destino"])
        intra+=nodes[e["ley_origen"]]["sector"]==nodes[e["ley_destino"]]["sector"];m+=int(e["menciones"])
    nt=len(set().union(*d.values())) if d else 0
    shared=Counter(pair for vals in d.values() for pair in itertools.combinations(sorted(vals),2))
    E=len(edges)
    return dict(instrumentos=len(ids),articulos_segmentados=sum(int(nodes[k]["articulos"]) for k in ids),
                articulos_citantes=len(d),instrumentos_citados=nt,menciones=m,incidencias=E,
                incidencias_dentro=intra,incidencias_entre=E-intra,proporcion_dentro=div(intra,E),
                densidad_modos_activos=div(E,len(d)*nt),ciclos_cuatro=sum(n*(n-1)//2 for n in shared.values()),
                incidencia_con_localizador=sum(int(e["con_localizador"])>0 for e in edges),
                incidencia_sin_localizador=sum(int(e["menciones"])>int(e["con_localizador"]) for e in edges),
                pares_dirigidos_entre_ordenamientos=len({(e["ley_origen"],e["ley_destino"]) for e in edges}))

def main():
    ap=argparse.ArgumentParser();ap.add_argument("corte");cut=ap.parse_args().corte
    out=BASE/"resultados"/cut
    nodes={r["id"]:r for r in readtable(out/"control_segmentacion.csv")}
    edges=readtable(out/"incidencias.csv");p={k for k,r in nodes.items() if r["estado_catalogo"] in SEL}
    cohorts={"principal":p,"sin_transicion_gradual":p-{"005"},"principal_sin_Constitucion":p-{"001"},"catalogo_documental":set(nodes)}
    sensitivity=[]
    for label,ids in cohorts.items():
        e=[r for r in edges if r["ley_origen"] in ids and r["ley_destino"] in ids]
        sensitivity.append({"vista":label,**metrics(e,ids,nodes)})
    main_edges=[r for r in edges if r["ley_origen"] in p and r["ley_destino"] in p]
    sensitivity.append({"vista":"principal_solo_titulos_oficiales",**metrics([{**r,"menciones":int(r["por_titulo_oficial"]),"con_localizador":0} for r in main_edges if int(r["por_titulo_oficial"])],p,nodes)})
    # En la vista de títulos exactos no se desagrega el tipo de localizador por artículo.
    sensitivity[-1]["incidencia_con_localizador"]=None;sensitivity[-1]["incidencia_sin_localizador"]=None
    writecsv(out/"sensibilidad.csv",sensitivity)
    sectors=sorted({r["sector"] for r in nodes.values()});se=defaultdict(list);mat=defaultdict(list)
    for r in main_edges:
        so=nodes[r["ley_origen"]]["sector"];st=nodes[r["ley_destino"]]["sector"]
        se[so].append(r);mat[so,st].append(r)
    rows=[]
    def dr(i,j):return len(mat[i,j])
    for so in sectors:
        es=se[so];inc=dr(so,so);outgoing=len(es)-inc;incoming=sum(dr(ss,so) for ss in sectors if ss!=so)
        rows.append(dict(sector=so,instrumentos=sum(nodes[k]["sector"]==so for k in p),articulos_citantes=len({e["id_articulo"] for e in es}),incidencias_emitidas=len(es),
                         dentro=inc,hacia_otros=outgoing,desde_otros=incoming,incidencias_recibidas=inc+incoming,
                         proporcion_salida_intersectorial=div(outgoing,len(es)),menciones_emitidas=sum(int(e["menciones"]) for e in es)))
    assert sum(x["incidencias_emitidas"] for x in rows)==len(main_edges)==sum(x["incidencias_recibidas"] for x in rows)
    assert sum(x["hacia_otros"] for x in rows)==sum(x["desde_otros"] for x in rows)
    writecsv(out/"sectores.csv",rows)
    writecsv(out/"flujos_entre_sectores.csv",({"sector_origen":a,"sector_destino":b,"incidencias":dr(a,b),
             "menciones":sum(int(e["menciones"]) for e in mat[a,b])} for a in sectors for b in sectors))
    writecsv(out/"matriz_12x12.csv",({"sector_origen":a,**{b:dr(a,b) for b in sectors}} for a in sectors))
    evidencia=readtable(out/"evidencia_CDPD.csv");pares=[]
    for a,b in itertools.combinations(sorted(CDPD),2):
        ab=[r for r in evidencia if r["ley_origen"]==a and r["ley_destino"]==b];ba=[r for r in evidencia if r["ley_origen"]==b and r["ley_destino"]==a]
        pares.append(dict(id_a=a,ley_a=nodes[a]["titulo"],id_b=b,ley_b=nodes[b]["titulo"],presencia=int(bool(ab or ba)),
                          menciones_a_b=len(ab),menciones_b_a=len(ba),
                          articulos_a_b=" | ".join(sorted({r["articulo"] for r in ab})),articulos_b_a=" | ".join(sorted({r["articulo"] for r in ba}))))
    writecsv(out/"21_pares_CDPD.csv",pares)
    if cut=="diciembre":
        dest=out/"redes";dest.mkdir(exist_ok=True)
        graphml(dest/"global.graphml",main_edges,nodes)
        names=[]
        for i,sector in enumerate(sectors,1):
            name=f"sector_{i:02d}.graphml";graphml(dest/name,se[sector],nodes);names.append({"archivo":name,"sector_origen":sector,"incidencias":len(se[sector])})
        writecsv(dest/"indice.csv",names)
    print(sensitivity[0]);print("CDPD",sum(r["presencia"] for r in pares),len(pares))
if __name__=="__main__":main()

