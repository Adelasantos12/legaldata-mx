"""Estructura de la matriz de incidencia y contraste de coincidencia temática sobre la red de dos modos."""
import json
from collections import Counter
import numpy as np
from catalogo import BASE
from segmentar import readtable

def main(en_bloque=False):
    d=BASE/"resultados/diciembre"
    nodes={x["id"]:x for x in readtable(d/"control_segmentacion.csv")}
    chosen={k for k,x in nodes.items() if x["estado_catalogo"] in ("seleccionado","transición gradual")}
    edges=[r for r in readtable(d/"incidencias.csv") if r["ley_origen"] in chosen and r["ley_destino"] in chosen]
    if en_bloque:
        edges=[r for r in edges if int(r["menciones"])>int(r["con_localizador"])]
    sectors={s:i for i,s in enumerate(sorted({r["sector"] for r in nodes.values()}))}
    gs={k:sectors[r["sector"]] for k,r in nodes.items()}
    # Igual que en la receta histórica, se restringe la prueba a artículos con dos o más destinos.
    degree=Counter(r["id_articulo"] for r in edges)
    es=[r for r in edges if degree[r["id_articulo"]]>=2]
    arts={a:i for i,a in enumerate(sorted({r["id_articulo"] for r in es}))}
    leyes={t:i for i,t in enumerate(sorted({r["ley_destino"] for r in es}))}
    src=np.array([arts[r["id_articulo"]] for r in es]);dst=np.array([leyes[r["ley_destino"]] for r in es])
    n,m=len(arts),len(leyes);nr=np.bincount(src,minlength=n);nc=np.bincount(dst,minlength=m)
    sr=np.array([gs[a.split("::")[0]] for a in arts]);st=np.array([gs[t] for t in leyes])
    B=np.zeros((n,m),dtype=np.float64);B[src,dst]=1
    same=(sr[:,None]==st[None,:]).astype(float)
    # Residualización de la variable de coincidencia para calcular el mismo coeficiente OLS en cada permutación.
    rr=np.log1p(nr);cc=np.log1p(nc)
    rbase=rr-rr.mean();cbase=cc-cc.mean()
    centered=same-same.mean()
    pred=centered-(centered.mean(axis=1)@rbase/(rbase@rbase))*rbase[:,None]-(centered.mean(axis=0)@cbase/(cbase@cbase))*cbase[None,:]
    den=(pred*pred).sum();beta=float(pred[src,dst].sum()/den)
    X=np.column_stack((np.ones(n*m),same.ravel(),np.repeat(rr,m),np.tile(cc,n)))
    alt_beta=float(np.linalg.lstsq(X,B.ravel(),rcond=None)[0][1]);assert abs(beta-alt_beta)<1e-10
    G=len(sectors);total=len(es)
    def barber(g1,g2):
        obs=(g1[src]==g2[dst]).sum()/total
        return float(obs-np.dot(np.bincount(g1,weights=nr,minlength=G),np.bincount(g2,weights=nc,minlength=G))/(total*total))
    q=barber(sr,st);rng=np.random.default_rng(20260804)
    null=np.empty(1000)
    for i in range(len(null)):
        u=rng.permutation(n);v=rng.permutation(m)
        null[i]=pred[u[src],v[dst]].sum()/den
    # Permutar macromaterias entre ordenamientos, conservando pertenencia de los artículos a su ley.
    primary=sorted(chosen);idx={k:i for i,k in enumerate(primary)};g=np.array([gs[k] for k in primary])
    law_src=np.array([idx[a.split("::")[0]] for a in arts]);law_dst=np.array([idx[k] for k in leyes])
    bar_null=np.array([barber(v[law_src],v[law_dst]) for v in (rng.permutation(g) for _ in range(2000))])
    data={"universo":"incidencias nominales aceptadas, entre los 315 instrumentos seleccionados según catálogo incluyendo la transición",
          "subred":"grado de salida por artículo >=2","articulos":n,"ordenamientos_destino":m,"incidencias":total,
          "densidad_subred":float(total/(n*m)),"barber_Q":q,"barber_nulo_media":float(bar_null.mean()),
          "barber_permutaciones":len(bar_null),"barber_p_cola_superior":float((1+(bar_null>=q).sum())/(1+len(bar_null))),
          "QAP_coef_misma_macromateria":beta,"QAP_permutaciones":len(null),"QAP_p_dos_colas":float((1+(np.abs(null)>=abs(beta)).sum())/(1+len(null))),
          "verificacion_OLS_diferencia_absoluta":abs(beta-alt_beta),"semilla":20260804,
          "QAP_especificacion":"Modelo lineal de incidencia con intercepto, coincidencia de materia y log1p de los grados de ambos modos. Permutaciones independientes de filas y columnas.",
          "barber_nulo":"Permutación de las etiquetas entre leyes. Cada artículo hereda el grupo de su ley, también si la ley participa como destino.",
          "alcance":"Resultados condicionales a los títulos reconocidos y a la clasificación temática."}
    data["capa"]="sin localizador de artículo reconocido" if en_bloque else "toda mención nominal externa aceptada"
    filename="medidas_bimodales_sin_localizador.json" if en_bloque else "medidas_bimodales.json"
    (d/filename).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    print(n,m,total,round(q,4),round(beta,6),data["QAP_p_dos_colas"])
if __name__=="__main__":
    main()
    main(True)

