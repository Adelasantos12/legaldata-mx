"""Regenera el atlas a partir del paquete federal congelado. Python 3, NetworkX, NumPy y SciPy."""
import argparse
import base64
import csv
import gzip
import hashlib
import io
import itertools
import json
import math
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
COHORT = {"109", "126", "173", "199", "206", "215", "236"}
SEED = 20261215
SHORT = {"001":"Constitución", "002":"Código Civil Federal", "010":"Código Penal Federal",
         "109":"Vivienda", "126":"Seguro Social", "173":"Trabajo", "199":"Educación",
         "206":"Movilidad y Seguridad Vial", "215":"Salud", "236":"Inclusión de las Personas con Discapacidad"}
PALETTE = ["#00746e","#b64c63","#a97608","#765aad","#21659a","#c15328",
           "#5d618c","#518239","#957151","#118599","#8f4b85","#516d52"]

def read_csv_bytes(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))

class Fuentes:
    def __init__(self, location):
        self.location = location
        self.archive = zipfile.ZipFile(location) if location.is_file() else None

    def content(self, name):
        return self.archive.read(name) if self.archive else (self.location / name).read_bytes()

    def rows(self, name):
        return read_csv_bytes(self.content(name))

def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def short_title(row):
    title = row["titulo"]
    if row["id"] in SHORT:
        return SHORT[row["id"]]
    return re.sub(r"^([A-ZÁÉÍÓÚÜÑ]{2,})\b", lambda m:m[0].capitalize(), title)

def four_cycles(inc):
    shared = Counter(pair for targets in inc.values() for pair in itertools.combinations(sorted(targets), 2))
    return sum(n*(n-1)//2 for n in shared.values())

def positions(graph):
    """Coordenadas fijas. Los aislados se colocan fuera del componente principal."""
    undirected = graph.to_undirected()
    components = sorted(nx.connected_components(undirected), key=lambda c:(-len(c), min(c)))
    core = components[0]
    sub = nx.Graph()
    sub.add_nodes_from(sorted(core))
    for a,b,d in sorted(graph.edges(data=True)):
        if a in core:
            strength = sub.get_edge_data(a,b,{}).get("fuerza",0) + math.log1p(d["articles"])
            sub.add_edge(a,b,fuerza=strength)
    pos = nx.spring_layout(sub,seed=SEED,weight="fuerza",iterations=240,method="force")
    ids = list(pos)
    xy = np.array([pos[k] for k in ids])
    # Comprensión radial suave para conservar visibles el núcleo y la periferia.
    radii = np.linalg.norm(xy,axis=1)
    xy *= (radii.clip(.0001)**(-.52))[:,None]
    xy /= np.max(np.abs(xy),axis=0)
    xy *= np.array([.9,.84])
    for _ in range(90):
        diff = xy[:,None,:]-xy[None,:,:]
        distances = np.sqrt((diff**2).sum(axis=2))
        np.fill_diagonal(distances,10)
        force = np.maximum(.060-distances,0)/np.maximum(distances,1e-8)*.34
        xy += (diff*force[:,:,None]).sum(axis=1)
    result = {k:[round(float(x),4),round(float(y),4)] for k,(x,y) in zip(ids,xy)}
    others = [k for c in components[1:] for k in sorted(c)]
    for i,k in enumerate(others):
        phi=2*math.pi*i/len(others)
        result[k]=[round(1.06*math.cos(phi),4),round(.99*math.sin(phi),4)]
    return result

def cug(incidence, repetitions):
    """Nulo condicional uniforme por fila. Se prohíben las citas a la propia ley."""
    multi = {a:v for a,v in incidence.items() if len(v)>=2}
    targets = sorted(set.union(*multi.values()))
    nt = len(targets)
    by_id = {k:i for i,k in enumerate(targets)}
    generators = []
    for aid, dst in sorted(multi.items()):
        excluded = by_id.get(aid.split("::")[0])
        allowed = np.array([j for j in range(nt) if j!=excluded],dtype=int)
        generators.append((allowed,len(dst)))
    obs = four_cycles(multi)
    null = []
    rng = np.random.default_rng(SEED)
    for _ in range(repetitions):
        pairs = Counter()
        for available,degree in generators:
            draw = sorted(rng.choice(available, size=degree, replace=False).tolist())
            pairs.update(itertools.combinations(draw,2))
        null.append(sum(v*(v-1)//2 for v in pairs.values()))
    return dict(estadistico="ciclos de cuatro", observados=obs, articulos=len(multi), destinos_posibles=nt,
                replicas=repetitions, semilla=SEED, media=float(np.mean(null)),minimo=min(null),maximo=max(null),
                p_cola_superior=(1+sum(x>=obs for x in null))/(repetitions+1),
                condicion="Grados de salida del artículo fijos, destinos distintos, excluida su propia ley. Los grados de entrada varían.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("datos",type=Path,help="Paquete de medición ZIP o su carpeta descomprimida")
    ap.add_argument("--plantilla",type=Path,default=HERE/"red_federal.html")
    ap.add_argument("--salida",type=Path,default=HERE)
    args=ap.parse_args()
    src=Fuentes(args.datos)
    out=args.salida
    out.mkdir(parents=True,exist_ok=True)
    prefix="resultados/diciembre/"
    controls=src.rows(prefix+"control_segmentacion.csv")
    laws={r["id"]:r for r in controls if r["estado_catalogo"] in {"seleccionado","transición gradual"}}
    manifest={r["id"]:r for r in src.rows("datos/manifiesto_markdown.csv")}
    sectors=sorted({r["sector"] for r in laws.values()})
    sector_num={s:i for i,s in enumerate(sectors)}
    ids=sorted(laws)
    order={k:i for i,k in enumerate(ids)}
    groups=defaultdict(list)
    incidence=defaultdict(set)
    article_sets=defaultdict(set)
    recorded=set()
    for r in src.rows(prefix+"incidencias.csv"):
        a,b=r["ley_origen"],r["ley_destino"]
        if a not in laws or b not in laws:
            continue
        assert a!=b and (r["id_articulo"],b) not in recorded
        recorded.add((r["id_articulo"],b))
        incidence[r["id_articulo"]].add(b)
        article_sets[a].add(r["id_articulo"])
        groups[a,b].append([r["articulo"],int(r["pagina_primera"]),int(r["menciones"])])
    graph=nx.DiGraph()
    graph.add_nodes_from(ids)
    for (a,b), evidence in sorted(groups.items()):
        graph.add_edge(a,b,articles=len(evidence),mentions=sum(e[2] for e in evidence))
    xy=positions(graph)
    bet=nx.betweenness_centrality(graph,normalized=True,weight=None)
    # Intermediación dirigida entre pares origen–destino de distintas macromaterias.
    cross_paths=Counter()
    sizes=Counter(r["sector"] for r in laws.values())
    for name in sectors:
        sources=[k for k in ids if laws[k]["sector"]==name]
        targets=[k for k in ids if laws[k]["sector"]!=name]
        cross_paths.update(nx.betweenness_centrality_subset(graph,sources,targets,normalized=False))
    traversals=sum(dist-1 for a,reachable in nx.all_pairs_shortest_path_length(graph) for b,dist in reachable.items() if laws[a]["sector"]!=laws[b]["sector"])
    assert abs(sum(cross_paths.values())-traversals)<1e-6
    possible=len(ids)**2-sum(n*n for n in sizes.values())
    cross_bet={k:cross_paths[k]/(possible-2*(len(ids)-sizes[laws[k]["sector"]])) for k in ids}
    # Comprobación por NetworkX sobre una segunda representación independiente de la matriz sectorial.
    official_flow={(r["sector_origen"],r["sector_destino"]):int(r["incidencias"]) for r in src.rows(prefix+"flujos_entre_sectores.csv")}
    flows=Counter()
    for (a,b), records in groups.items():
        flows[laws[a]["sector"],laws[b]["sector"]]+=len(records)
    assert all(flows[k]==v for k,v in official_flow.items()) and sum(flows.values())==len(recorded)
    directed_rows=[]
    for (a,b),rows in sorted(groups.items()):
        directed_rows.append(dict(id_origen=a,id_destino=b,sector_origen=laws[a]["sector"],sector_destino=laws[b]["sector"],
                                  articulos_citantes=len(rows),menciones=sum(r[2] for r in rows)))
    write_csv(out/"remisiones_ley_a_ley.csv",directed_rows)
    nodes=[]; law_rows=[]
    for k in ids:
        r=laws[k]; s=r["sector"]; label=short_title(r); m=manifest[k]
        incoming=[(a,d) for a,_,d in graph.in_edges(k,data=True)]
        outgoing=[(b,d) for _,b,d in graph.out_edges(k,data=True)]
        ni=sum(d["articles"] for _,d in incoming); no=sum(d["articles"] for _,d in outgoing)
        law_rows.append(dict(id=k,titulo=r["titulo"],sector=s,articulos_ordinarios=int(r["articulos"]),
                            leyes_que_la_citan=len(incoming),leyes_a_las_que_remite=len(outgoing),articulos_citantes_propios=len(article_sets[k]),
                            incidencias_recibidas=ni,incidencias_emitidas=no,
                            incidencias_desde_otro_sector=sum(d["articles"] for a,d in incoming if laws[a]["sector"]!=s),
                            incidencias_hacia_otro_sector=sum(d["articles"] for b,d in outgoing if laws[b]["sector"]!=s),
                            intermediacion_dirigida_normalizada=round(bet[k],10),intermediacion_entre_sectores_normalizada=round(cross_bet[k],10)))
        nodes.append([k,r["titulo"],label,sector_num[s],*xy[k],m["archivo"],m["fuente_pdf"],round(bet[k],8),round(cross_bet[k],8)])
    write_csv(out/"medidas_por_ley.csv",law_rows)
    sector_rows=[]
    for r in src.rows(prefix+"sectores.csv"):
        s=r["sector"]; edges={a:v for a,v in incidence.items() if laws[a.split("::")[0]]["sector"]==s}
        targets=set.union(*edges.values())
        neighbors={(a,b) for a,b in groups if laws[a]["sector"]==s}
        sector_rows.append(dict(**r,leyes_destino_distintas=len(targets),pares_ley_ley_dirigidos=len(neighbors),
                         densidad_bimodal_activos=round(sum(map(len,edges.values()))/(len(edges)*len(targets)),9),
                         ciclos_de_cuatro=four_cycles(edges)))
    write_csv(out/"medidas_por_sector.csv",sector_rows)
    cohort=[r for r in directed_rows if r["id_origen"] in COHORT and r["id_destino"] in COHORT]
    components=sorted(nx.weakly_connected_components(graph),key=len,reverse=True)
    official=src.rows(prefix+"21_pares_CDPD.csv")
    for r in official:
        a,b=r["id_a"],r["id_b"]
        assert int(r["menciones_a_b"])==sum(x[2] for x in groups.get((a,b),[])) and int(r["menciones_b_a"])==sum(x[2] for x in groups.get((b,a),[]))
    counts=dict(instrumentos=len(laws),articulos_ordinarios=sum(int(r["articulos"]) for r in laws.values()),articulos_citantes=len(incidence),
                instrumentos_citados=len(set.union(*incidence.values())),incidencias=len(recorded),
                menciones=sum(x["menciones"] for x in directed_rows),incidencias_intersectoriales=sum(v for (a,b),v in flows.items() if a!=b),
                pares_dirigidos=graph.number_of_edges(),densidad_leyes=nx.density(graph),leyes_aisladas=nx.number_of_isolates(graph),
                componentes_debiles=len(components),tamano_mayor_componente_debil=len(components[0]),
                ciclos_de_cuatro=four_cycles(incidence),pares_cdpd_con_mencion=sum(int(x["presencia"]) for x in official),
                direcciones_cdpd=len(cohort),incidencias_cdpd=sum(x["articulos_citantes"] for x in cohort),menciones_cdpd=sum(x["menciones"] for x in cohort))
    assert (counts["incidencias"],counts["pares_dirigidos"],counts["ciclos_de_cuatro"],counts["menciones_cdpd"])==(5626,2405,5384,42)
    null=cug(incidence,999)
    model=json.loads(src.content(prefix+"medidas_bimodales.json"))
    eq=src.rows(prefix+"cohesion_cuatro_ciclos.csv")
    summary=dict(corte="2026-12-15",red=counts,bimodal=model,equivalencia=eq,nulo_adicional=null)
    (out/"medidas.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    # La información de la selección y las páginas se conserva para cada artículo y para cada par.
    evidence=[[order[a],order[b],rows] for (a,b),rows in sorted(groups.items())]
    examples=defaultdict(list)
    for r in src.rows(prefix+"evidencia_CDPD.csv"):
        examples[order[r["ley_origen"]],order[r["ley_destino"]]].append([r["articulo"],int(r["pagina"]),r["pasaje"]])
    data=dict(nodes=nodes,edges=evidence,sectors=sectors,colors=PALETTE,cohort=[order[k] for k in sorted(COHORT)],counts=counts,
              passages={f"{a}-{b}":v for (a,b),v in examples.items()},barber=model["barber_Q"],cug=null)
    binary=json.dumps(data,ensure_ascii=False,separators=(",",":")).encode()
    payload=base64.b64encode(gzip.compress(binary,compresslevel=9,mtime=0)).decode("ascii")
    template=args.plantilla.read_text(encoding="utf-8")
    template,n=re.subn(r'(<script id="datos" type="application/octet-stream">)[^<]*(</script>)',lambda m:m[1]+payload+m[2],template)
    assert n==1
    (out/"red_federal.html").write_text(template,encoding="utf-8")
    print(json.dumps(counts,ensure_ascii=False));print(null)
    print("Intermediación",[(r["id"],r["intermediacion_dirigida_normalizada"]) for r in sorted(law_rows,key=lambda z:-z["intermediacion_dirigida_normalizada"])[:5]])

if __name__=="__main__":
    main()

