"""Contrasta las tablas, salidas gráficas y reglas lingüísticas del corte."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from algoritmo_verbos import evaluar, ESCENARIOS

HERE=Path(__file__).resolve().parent
NS={"g":"http://www.gexf.net/1.2draft","v":"http://www.gexf.net/1.2draft/viz"}
EXPECTED={"leyes-federales":(315,2405),"articulos-federales":(4426,5626),
          "leyes-discapacidad":(7,11),"articulos-discapacidad":(39,35),
          "dependencias-leyes":(337,891),"mandatos-discapacidad":(55,45)}
def close(a,b):
    if not math.isclose(a,b,abs_tol=1e-9):
        raise AssertionError((a,b))

def verificar(carpeta,replica=None):
    u=json.loads((carpeta/"datos.json").read_text())
    t=u["resumen"];m={r["id"]:r for r in u["mandatos"]};edge=u["vinculos"]
    assert (len(m),len(u["actores"]),len(edge))==(28,27,45)
    control={r["actor"]:r for r in u["medidas"]}
    assert len(set((p["actor"],p["mandato"]) for p in edge))==45
    for v in m.values():
        assert v["texto"] and v["fuente_pdf"].endswith("#page="+str(v["pagina"])) and v["pagina_fin"]>=v["pagina"]>=1
        vv=[p for p in edge if p["mandato"]==v["id"]]
        assert any(p["rol"]=="T" for p in vv)
        close(sum(p["reparto_por_disposicion"] for p in vv),v["peso_verbal"]*v["peso_modal"])
        for p in vv:
            assert p["actor"] in control
            close(p["base"],v["peso_verbal"]*v["peso_modal"]*p["peso_rol"])
    for a,r in control.items():
        vv=[p for p in edge if p["actor"]==a]
        for k in ESCENARIOS:
            close(r[k],sum(p[k] for p in vv))
            assert r["rango_"+k]==1+sum(t[k]>r[k] for t in control.values())
    close(sum(r["base"] for r in control.values()),33.25)
    assert [(p["actor"],p["base"]) for p in edge if p["mandato"]=="M03"]==[("salud",1),("conadis",.5)]
    assert not any(p["base"] for p in edge if p["rol"]=="P")
    assert sum(p["base"]>0 for p in edge)==43
    checks={"M02":("celebrar","facultad"),"M03":("emitir","encargo"),"M04":("expedir","encargo"),
            "M23":("contar con","encargo"),"M24":("negarse","prohibición"),"M26":("emitir","encargo"),
            "M27":("impulsar","competencia"),"M28":("coordinar|supervisar|evaluar","encargo")}
    for k,(lem,mode) in checks.items():
        assert (m[k]["verbos"],m[k]["modo"])==(lem,mode)
    # Tres artículos de la LGIPD fuera de las unidades puntuadas.
    art30="Las instituciones de administración e impartición de justicia implementarán programas de capacitación y sensibilización dirigidos a su personal, sobre la atención a las personas con discapacidad."
    assert evaluar(art30)["verbos"]==["implementar"]
    art9="Queda prohibido cualquier tipo de discriminación contra las personas con discapacidad en el otorgamiento de seguros de salud o de vida."
    assert evaluar(art9)["estado"]=="revisión" # Prohibición nominal. Carece de un sujeto explícito en la oración.
    art13="En el Sistema Nacional de Bibliotecas y salas de lectura, entre otros, se incluirán equipos de cómputo con tecnología adaptada"
    assert evaluar(art13)["estado"]=="revisión" # Formulación impersonal.
    assert evaluar("No podrán autorizar el trámite")["modo"]=="prohibición"
    assert evaluar("Podrán no autorizar el trámite")["estado"]=="revisión"
    assert evaluar("Deberán emitir el certificado, salvo que se acredite una excepción")["estado"]=="revisión"
    data=gzip.decompress((carpeta/"menciones_por_articulo.csv.gz").read_bytes()).decode()
    rows=list(csv.DictReader(io.StringIO(data)))
    assert len(rows)==len({(r["fuente"],r["dependencia"]) for r in rows})==3122
    assert len({(r["ley"],r["dependencia"]) for r in rows})==891
    assert len({r["ley"] for r in rows})==265 and len({r["dependencia"] for r in rows})==22
    assert sum(int(r["menciones"]) for r in rows)==4247
    assert t["articulos_ordinarios"]==43389
    for g,(n,e) in EXPECTED.items():
        tree=ET.parse(carpeta.parent/"gephi"/(g+".gexf"))
        nodes=tree.findall(".//g:node",NS);edges=tree.findall(".//g:edge",NS)
        ids={s.attrib["id"] for s in nodes}
        assert len(ids)==len(nodes)==n and len(edges)==e
        assert all(z.find("v:position",NS) is not None and z.find("v:color",NS) is not None for z in nodes)
        assert all(z.attrib["source"] in ids and z.attrib["target"] in ids for z in edges)
        if g=="mandatos-discapacidad":
            ge={(z.get("source"),z.get("target")):float(z.get("weight")) for z in edges}
            assert ge=={(p["actor"],p["mandato"]):p["base"] for p in edge}
        if g=="dependencias-leyes":
            ge={(z.get("source")[1:],z.get("target")):int(z.get("weight")) for z in edges}
            assert ge==dict(Counter((r["ley"],r["dependencia"]) for r in rows))
    same=[]
    if replica:
        for name in ["mandatos.csv","participaciones.csv","medidas_por_actor.csv","resumen.json","control_vivienda.json","datos.json",
                     "menciones_por_articulo.csv.gz","candidatos_para_revision.csv.gz"]:
            a=(carpeta/name).read_bytes();b=(replica/name).read_bytes()
            assert a==b,name
            same.append(name)
    return dict(grafos_verificados=len(EXPECTED),escenarios=len(ESCENARIOS),controles_textuales=True,
                archivos_identicos_en_replica=len(same),sha256_registro=hashlib.sha256((carpeta/"mandatos.csv").read_bytes()).hexdigest())

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--replica",type=Path,help="Resultados de una segunda extracción desde Markdown o PDF")
    a=p.parse_args()
    print(json.dumps(verificar(HERE,a.replica),ensure_ascii=False,indent=2))

