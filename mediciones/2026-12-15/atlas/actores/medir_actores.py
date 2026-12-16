"""Reproduce la medición y propone pasajes para revisión. Python 3.10+, biblioteca estándar."""
import argparse
import bisect
import csv
import gzip
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from algoritmo_verbos import evaluar, ponderaciones, ESCENARIOS, PESOS_ROL

HERE = Path(__file__).resolve().parent
COHORTE = {"109", "126", "173", "199", "206", "215", "236"}
PIN = "https://github.com/Adelasantos12/legaldata-mx/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/"
PERTINENCIA = re.compile(r"discapaci|personas con movilidad limitada|ajustes? razonables?|accesibilidad|braille|lengua de señas", re.I)
FRACCION = re.compile(r"(?:^|(?<=[;:.])\s+)(?:[IVXLCDM]+(?:\.-?|[)])|[a-z]\))\s+")
NIVEL_LOCAL = re.compile(r"^\s+(?:(?:del?|en el) Estado de\b|de la Ciudad de México\b)", re.I)

def leer_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def escribir_csv(path, filas):
    s = io.StringIO(newline="")
    if not filas:
        raise ValueError(f"Sin observaciones en {path.name}")
    writer = csv.DictWriter(s, filas[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(filas)
    b = s.getvalue().encode("utf-8")
    path.write_bytes(gzip.compress(b, mtime=0) if path.suffix == ".gz" else b)

def guardar(path, objeto):
    path.write_text(json.dumps(objeto, ensure_ascii=False, indent=2) + "\n", encoding="utf8")

def texto_paginado(art):
    fragmentos, inicios, paginas, pos = [], [], [], 0
    for _, pagina, linea in art["lineas"]:
        t = " ".join(linea.split())
        if t:
            fragmentos.append(t)
            inicios.append(pos)
            paginas.append(pagina)
            pos += len(t) + 1
    return " ".join(fragmentos), lambda p: paginas[bisect.bisect_right(inicios, p)-1]

def dominios_catalogo(art):
    s, _ = texto_paginado(art)
    partes = re.split(r"\b[IVXL]+\.\s+(?=Secretaría|Agencia)", s)[1:]
    nombres = [re.split(r";|,\s+y\s*$|\.", p.strip(), maxsplit=1)[0].strip() for p in partes]
    if len(set(nombres)) != 22:
        raise ValueError("Revisar denominaciones del art. 26 LOAPF")
    return {f"D{i:02}": n for i, n in enumerate(nombres, 1)}

def evidencia(m, art):
    s, pagina = texto_paginado(art)
    if s.count(m["inicio"]) != 1:
        raise ValueError(f"Inicio ambiguo de {m.get('id', 'control')}")
    i = s.index(m["inicio"])
    j = s.index(m["fin"], i+len(m["inicio"])) + len(m["fin"])
    ctx = m.get("contexto", "")
    ci = None
    if ctx:
        if s[:i].count(ctx) != 1:
            raise ValueError(f"Cabecera ambigua de {m['id']}")
        ci = s.index(ctx)
        # La cabecera de una lista termina antes de la primera fracción.
        colon = s.find(":", ci, i)
        if colon != -1:
            ctx = s[ci:colon+1]
    return dict(texto=s[i:j], encabezado=ctx, pagina=pagina(i), pagina_fin=pagina(j-1),
                pagina_encabezado=pagina(ci) if ci is not None else "")

def sugerir(art, s, pagina):
    """Cribado temático con fracciones y oraciones. Las sugerencias exigen adjudicación."""
    limites = [0] + [m.end() for m in FRACCION.finditer(s)] + [len(s)]
    cabecera = s[:limites[1]].split(":")[0] if len(limites)>2 else ""
    for ini, fin in zip(limites, limites[1:]):
        parte = s[ini:fin]
        for m in re.finditer(r"(?:^|(?<=[.!?])\s+)([^.!?]+(?:[.!?]|$))", parte):
            t = m[1].strip()
            if len(t)<20 or (art["ley"]!="236" and not PERTINENCIA.search(t+" "+cabecera)):
                continue
            ev = evaluar(t, cabecera if ini else "")
            yield dict(ley=art["ley"], articulo=art["articulo"], unidad_fuente=art["id"],
                       pagina=pagina(ini+m.start(1)), texto=t, estado=ev["estado"], motivo=ev.get("motivo",""),
                       verbos="|".join(ev.get("verbos",[])), modalidad=ev.get("modo",""))

def main(raiz, salida):
    salida.mkdir(parents=True, exist_ok=True)
    codigo = json.loads((HERE/"codificacion.json").read_text())
    meta = {r["id"]:r for r in leer_csv(raiz/"datos/manifiesto_markdown.csv")}
    leyes = {r["id"]:r for r in leer_csv(raiz/"resultados/diciembre/control_segmentacion.csv") if r["estado_catalogo"] in {"seleccionado","transición gradual"}}
    # Misma selección analítica que la red de remisiones.
    if len(leyes) != 315:
        raise ValueError("Universo distinto del corte de 315 instrumentos")
    path = raiz/"resultados/diciembre/articulado.jsonl"
    with path.open() as f:
        catalogo = next(json.loads(line) for line in f if '"ley":"251","articulo":"26",' in line)
    departamentos = dominios_catalogo(catalogo)
    patron = re.compile(r"(?<!\w)(?:" + "|".join(f"(?P<{k}>{re.escape(v)})" for k,v in departamentos.items()) + r")(?!\w)",re.I)
    buscados = {(m["ley"], m["articulo"]) for m in [*codigo["mandatos"],codigo["control_sin_actor"]]}
    fuentes, incidencias, candidatos = {}, [], []
    ordinarios = 0
    with path.open() as f:
        for line in f:
            a = json.loads(line)
            if a["ley"] not in leyes:
                continue
            ordinarios += 1
            llave = a["ley"], a["clave"]
            if llave in buscados:
                if llave in fuentes:
                    raise ValueError(f"Rótulo duplicado en el piloto {llave}")
                fuentes[llave] = a
            s, pag = texto_paginado(a)
            if a["ley"] in COHORTE:
                candidatos.extend(sugerir(a,s,pag))
            hits = defaultdict(list)
            for m in patron.finditer(s):
                if not NIVEL_LOCAL.search(s[m.end():m.end()+70]):
                    hits[m.lastgroup].append((pag(m.start()), pag(m.end()-1), s[max(0,m.start()-60):m.end()+75]))
            for dep, refs in hits.items():
                incidencias.append(dict(ley=a["ley"], dependencia=dep, fuente=a["id"], articulo=a["articulo"],
                              menciones=len(refs), paginas="|".join(str(x) for x in sorted({v for p,q,_ in refs for v in range(p,q+1)})),
                              primer_pasaje=refs[0][2]))
    roles, actores = codigo["roles"], codigo["actores"]
    mandatos, participaciones = [], []
    indices = {}
    for m in codigo["mandatos"]:
        a = fuentes[m["ley"],m["articulo"]]
        e = evidencia(m,a)
        lec = evaluar(e["texto"],e["encabezado"])
        if lec["estado"] != "clasificado":
            raise ValueError(f"{m['id']} pendiente: {lec}")
        esperado = {"Facultad potestativa":"facultad","Atribución expresa":"competencia",
                    "Prohibición con sujetos alternativos":"prohibición"}.get(m["modalidad"],"encargo")
        if lec["modo"] != esperado:
            raise ValueError(f"{m['id']} modalidad distinta de la lectura de control: {lec}")
        row = {k:m[k] for k in ["id","ley","articulo","parte","funcion","accion","modalidad"]}
        row.update(e,verbos="|".join(lec["verbos"]),modo=lec["modo"],peso_verbal=lec["v"],peso_modal=lec["d"],
                   origen_verbo=lec["origen"],fuente_md=PIN+meta[m["ley"]]["archivo"]+"#artículo-"+m["articulo"],
                   fuente_pdf=meta[m["ley"]]["fuente_pdf"]+"#page="+str(e["pagina"]))
        mandatos.append(row)
        indices[m["id"]] = len(mandatos)-1
        suma_roles = sum(PESOS_ROL[tag.split(":")[1]] for tag in m["vinculos"].split())
        for tag in m["vinculos"].split():
            actor,rol = tag.split(":")
            if actor not in actores or rol not in roles:
                raise ValueError(tag)
            pesos = ponderaciones(lec,rol)
            pesos["reparto_por_disposicion"] = pesos["base"]/suma_roles
            participaciones.append(dict(actor=actor,mandato=m["id"],rol=rol,peso_rol=PESOS_ROL[rol],**pesos))
    if len({(x["actor"],x["mandato"]) for x in participaciones}) != len(participaciones):
        raise ValueError("Incidencia actor-disposición repetida")
    control = codigo["control_sin_actor"]
    control = dict(control,**evidencia(control,fuentes[control["ley"],control["articulo"]]))
    resumen_actores = []
    for id_,(nombre,grupo) in actores.items():
        vv = [p for p in participaciones if p["actor"]==id_]
        t = dict(actor=id_,nombre=nombre,tipo=grupo,incidencias=len(vv),leyes=len({mandatos[indices[p["mandato"]]]["ley"] for p in vv}))
        t["funciones"] = len({mandatos[indices[p["mandato"]]]["funcion"] for p in vv})
        t.update({k:sum(p["rol"]==k for p in vv) for k in roles})
        t.update({e:sum(p[e] for p in vv) for e in ESCENARIOS})
        resumen_actores.append(t)
    for e in ESCENARIOS:
        for t in resumen_actores:
            t["rango_"+e] = 1+sum(v[e]>t[e] for v in resumen_actores)
    grupos = defaultdict(list)
    for row in incidencias:
        grupos[row["ley"],row["dependencia"]].append(row)
    resumen = dict(corte=codigo["corte"],universo_leyes=len(leyes),articulos_ordinarios=ordinarios,
        dependencias_art26=len(departamentos),leyes_con_mencion=len({k[0] for k in grupos}),pares_ley_dependencia=len(grupos),
        incidencias_articulo_dependencia=len(incidencias),menciones_nominales=sum(i["menciones"] for i in incidencias),
        pares_sin_art26=sum(any(i["fuente"]!=catalogo["id"] for i in g) for g in grupos.values()),
        leyes_cohorte=len(COHORTE),leyes_con_mandatos=len({m["ley"] for m in mandatos}),mandatos=len(mandatos),
        actores=len(actores),incidencias_actor_mandato=len(participaciones),incidencias_con_peso_positivo=sum(p["base"]>0 for p in participaciones),
        articulos_con_mandato=len(fuentes)-int((control["ley"],control["articulo"]) not in {(m["ley"],m["articulo"]) for m in mandatos}),
        por_rol=dict(Counter(p["rol"] for p in participaciones)),modalidades=dict(Counter(m["modo"] for m in mandatos)),
        cribado=dict(Counter(q["estado"] for q in candidatos)),suma_pesos=sum(p["base"] for p in participaciones))
    leyes_ui={k:[r["titulo"],r["sector"],meta[k]["archivo"],meta[k]["fuente_pdf"]] for k,r in leyes.items()}
    pares=[[a,d,[[i["articulo"],i["paginas"],i["menciones"]] for i in g]] for (a,d),g in sorted(grupos.items())]
    ui = dict(resumen=resumen,leyes=leyes_ui,roles=roles,actores=actores,mandatos=mandatos,vinculos=participaciones,
              medidas=resumen_actores,dependencias=departamentos,pares=pares,control=control,cohorte=sorted(COHORTE))
    escribir_csv(salida/"mandatos.csv",mandatos)
    escribir_csv(salida/"participaciones.csv",participaciones)
    escribir_csv(salida/"medidas_por_actor.csv",resumen_actores)
    escribir_csv(salida/"menciones_por_articulo.csv.gz",incidencias)
    escribir_csv(salida/"candidatos_para_revision.csv.gz",candidatos)
    guardar(salida/"resumen.json",resumen)
    guardar(salida/"control_vivienda.json",control)
    (salida/"datos.json").write_text(json.dumps(ui,ensure_ascii=False,separators=(",",":"))+"\n")
    return resumen

def insertar_datos(ui_dir):
    """El atlas local funciona también desde file://."""
    import base64
    html = ui_dir/"index.html"
    if not html.is_file():
        return
    original = (ui_dir.parent/"red_federal.html").read_text()
    patron = r'(<script id="datos" type="application/octet-stream">)([^<]+)(</script>)'
    datos_atlas = json.loads(gzip.decompress(base64.b64decode(re.search(patron, original)[2])))
    u = json.loads((ui_dir/"datos.json").read_text())
    u["paleta"] = dict(zip(datos_atlas["sectors"],datos_atlas["colors"]))
    payload = json.dumps(u,ensure_ascii=False,separators=(",",":")).encode()
    comprimido = base64.b64encode(gzip.compress(payload,mtime=0)).decode()
    s,n = re.subn(patron,lambda m:m[1]+comprimido+m[3],html.read_text())
    if n!=1:
        raise ValueError("No se encontró el bloque de datos del atlas de actores")
    html.write_text(s)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiz",type=Path,required=True,help="Raíz materializada de la medición del corte")
    parser.add_argument("--salida",type=Path,default=HERE)
    args=parser.parse_args()
    print(json.dumps(main(args.raiz,args.salida),ensure_ascii=False,indent=2))
    insertar_datos(args.salida)

