"""Segmentación del articulado ordinario con coordenadas de página o línea y control de colisiones."""
import argparse
import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlparse

from catalogo import BASE, get_catalog, plain, writecsv

HISTORICOS={"099","204","283","A-CINE","A-CAFE"}
FUTUROS={"061","315"}
NUEVOS={
    "046":"Economía, comercio y empresa","061":"Hacienda, finanzas y fisco",
    "139":"Educación, ciencia, cultura y deporte","232":"Medio ambiente, territorio y recursos naturales",
    "277":"Infraestructura, comunicaciones y transporte","315":"Hacienda, finanzas y fisco",
    "A-CAFE":"Economía, comercio y empresa"
}
SUFFIX=r"(?:bis|ter|qu[aá]ter|quaterdecies|quinquies|quintus|sexies|sextus|septies|septimus|octies|octavus|nonies|nonus|decies|decimus|undecies|duodecies|terdecies|quaterdecies|quindecies|sexdecies|septendecies|octodecies|novodecies|vicies)"
# Las letras O y Ñ son sufijos jurídicos distintos del ordinal «o» y de la N.
PREFIX=r"(?:Art[ií]culo|ART[IÍ]CULO|Art\.|ART\.)"
LETTER=r"(?:[A-ZÑ]{1,3}|[a-zñ])(?=$|[.\s]*[.\-–:)]|[ \t]+(?i:"+SUFFIX+r")\b)"
PART=r"(?:[ \t]*\.?[ \t]*[-–]?[ \t]*(?i:"+SUFFIX+r")\b(?:[ \t\-–]+\d{1,3}(?!\w))?|[ \t]*\.?[-–][ \t]*(?:"+LETTER+r"|\d{1,3}(?!\w))|[ \t]+"+LETTER+r")"
LABEL=r"(?:\d{1,2}(?:,\d{3})+|\d{1,4})(?:(?:/o|[oº°])(?=[\s.\-–:)]|$))?(?:"+PART+r"){0,4}"
HEAD=re.compile(r"^"+PREFIX+r"\s+("+LABEL+r"|(?i:[úu]nico))(?=$|[ \t]*[.):º°]|[ \t]*[\-–](?=\s|$)|[ \t]*$)(.*)$")
META=re.compile(r"^[ \t>]*(?:[*_]+)?(?i:p[aá]rrafo|fracci[oó]n|art[ií]culo|inciso|cap[ií]tulo|t[ií]tulo|denominaci[oó]n|apartado|numeral)\s+(?i:adicionad|reformad|derogad|recorrid|publicad|aclarad|declarad|suprimid)")
PAGE_MD=re.compile(r"^<!--\s*P[aá]gina PDF (\d+)\s*-->")
SIGN=re.compile(r"^(?:En cumplimiento de lo dispuesto por la fracci[oó]n I del [Aa]rt[ií]culo 89|Sal[oó]n de [Ss]esiones del (?:H\.|Honorable)|Ciudad de M[eé]xico, a \d+ de )",re.I)

def keynum(text):
    s=display(text).upper().replace("Ñ","§")
    s="".join(c for c in unicodedata.normalize("NFKD",s) if not unicodedata.combining(c)).replace("§","Ñ")
    return "-".join(re.findall(r"\d+|[A-ZÑ]+",s.lower().upper())).lower()

def display(raw):
    raw=raw.replace(",", "").replace("/o", "o")
    raw=re.sub(r"^(\d+)[oº°](?=[.\s\-–]|$)",r"\1",raw)
    return " ".join(raw.replace("–","-").split()).strip(".")

def mdline(line):
    return re.sub(r"^\s*(?:#{1,6}\s*|>+\s*)?","",line).replace("**","").strip()

def body_end(line):
    s=plain(line)
    compact=s.replace(" ","")
    return (compact in {"transitorio","transitorios","articulostransitorios","articulotransitorio","disposicionestransitorias",
                        "disposiciontransitoria","transitorias","articulostransitorio","transitoriosdelaley","decretosdereforma"}
            or s.startswith(("transitorios de los decretos","articulos transitorios de","transitorios del decreto","transitorios de la ley"))
            or bool(SIGN.match(line)))

def clean_pages(raw,markdown):
    lines=[]; gline=0; page=0
    for pg,block in enumerate(raw.split("\f"),1):
        if not markdown:page=pg
        fragment=block.splitlines()
        start=0
        if not markdown:
            for i,l in enumerate(fragment[:14]):
                if "secretaria de servicios parlamentarios" in plain(l):
                    start=i+1
                    break
        in_yaml=markdown and pg==1 and bool(fragment) and fragment[0].strip()=="---"
        for i,ln in enumerate(fragment):
            gline+=1
            if in_yaml:
                if i>0 and ln.strip()=="---": in_yaml=False
                continue
            marker=PAGE_MD.match(ln.strip())
            if marker:
                page=int(marker.group(1))
                continue
            if i<start:continue
            t=mdline(ln)
            if not t:continue
            if re.fullmatch(r"\d{1,4}\s+(?:de|/)\s+\d{1,4}",t,re.I):continue
            if re.match(r"(?i)^(?:[úu]ltima[s]? reforma[s]? DOF|nueva (?:Ley|Constitución|Reglamento) DOF|Secretaría de Servicios Parlamentarios|CÁMARA DE DIPUTADOS DEL H\. CONGRESO|Secretaría General$)",t):continue
            if META.match(ln):continue
            lines.append((gline,page,t,ln))
    return lines

def segments(raw,markdown,ident):
    lines=clean_pages(raw,markdown)
    result=[];seen=Counter(); issues=[]; endmarker=""; current=None;editorial=False
    for line,page,t,original in lines:
        if current and body_end(t):
            endmarker=t
            break
        if ident=="012":t=t.lstrip('"“')
        if ident=="170" and re.match(r"^Artículos 135\.-(?:\s+Se considera videograma|$)",t):
            t=t.replace("Artículos 135", "Artículo 135", 1)
        if not markdown and ident=="002" and page in {173,197,221,224}:
            if t.startswith("Nota: El Artículo 14 Transitorio"): editorial=True
            if editorial:
                if "ante Notario." in t: editorial=False
                continue
        m=HEAD.match(t)
        if ident=="273" and m is None:
            m=re.match(r"^ARTICULO (PRIMERO|SEGUNDO|TERCERO|CUARTO)\.?(.*)$",t)
        if not markdown and ident=="314" and page==204 and t=="Art. 1,824.":m=None
        if ident=="A-CAFE" and current and current["clave"]=="6" and t=="Artículo 5o.":
            m=None
        if m:
            lab=display(m[1]);rest=m[2].strip()
            if rest.startswith((",",";")):m=None
            elif not current and plain(lab)=="unico" and re.search(r"se (?:expide|crea|reforma|adiciona|emite|establece|aprueba)",rest,re.I):
                continue
        if m:
            key=keynum(lab)
            seen[key]+=1
            if seen[key]>1:issues.append({"id":ident,"articulo":lab,"pagina":page,"linea":line,"incidencia":"rótulo repetido","muestra":t[:170]})
            current={"ley":ident,"articulo":lab,"clave":key,"ocurrencia":seen[key],
                     "id":ident+"::"+key+(("#"+str(seen[key])) if seen[key]>1 else ""),
                     "desde":line,"hasta":line,"pagina_inicio":page,"pagina_fin":page,"lineas":[]}
            result.append(current)
            rest=re.sub(r"^[\s.º°):–\-]+","",rest)
            if rest:current["lineas"].append([line,page,rest])
        elif current:
            current["lineas"].append([line,page,t])
        if current:
            current["hasta"]=line
            current["pagina_fin"]=page
    return result,issues,endmarker

def sector_class(id):
    if id in HISTORICOS:return "histórico"
    if id in FUTUROS:return "publicado para 2027"
    return "transición gradual" if id=="005" else "seleccionado"

def origmatch(r,index):
    candidates=[Path(unquote(urlparse(r["movil"]).path)).stem,r["titulo"],Path(urlparse(r["pdf"]).path).stem]
    return next((index[plain(t)] for t in candidates if plain(t) in index),None)

def readtable(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def main():
    args=argparse.ArgumentParser()
    args.add_argument("corte",choices=["junio","diciembre"])
    args.add_argument("--historico",type=Path,default=None)
    opt=args.parse_args()
    out=BASE/"resultados"/opt.corte;out.mkdir(parents=True,exist_ok=True)
    years=opt.corte
    if opt.historico:
        v=opt.historico/"v04-09-06-2026 LeyeFed"
        index={plain(f.stem):f for f in v.glob("*.md")}
        codebook={r["id"]:r["macro_materia"] for r in readtable(opt.historico/"red_v5/nodos_con_materia.csv")}
    else:
        index={};codebook={}
    saved={r["id"]:r for r in readtable(BASE/"datos/sectores.csv")} if (BASE/"datos/sectores.csv").exists() else {}
    catalog=get_catalog();controls=[];issues=[]; sectors=[]
    with (out/"articulado.jsonl").open("w",encoding="utf-8") as fh:
        for r in catalog:
            k=r["id"];hist=origmatch(r,index) if index else None
            sector=codebook.get(hist.stem if hist else "",NUEVOS.get(k)) or saved.get(k,{}).get("sector")
            assert sector,(k,r["titulo"])
            sectors.append({"id":k,"titulo":r["titulo"],"sector":sector,"origen_sector":"asignación para el corte" if k in NUEVOS else "codificación histórica por identidad",
                            "archivo_junio":hist.name if hist else saved.get(k,{}).get("archivo_junio","")})
            if years=="junio":
                if hist is None: continue
                f=hist;markdown=True
            else:
                f=BASE/"fuentes/textos_pdf"/(k+".txt");markdown=False
                if not f.exists():raise RuntimeError(f"Falta {f}")
            raw=f.read_text(encoding="utf-8-sig")
            group,errors,endmarker=segments(raw,markdown,k)
            issues.extend(errors)
            for a in group:fh.write(json.dumps(a,ensure_ascii=False,separators=(",",":"))+"\n")
            # Estado catalográfico histórico aproximado sólo para el contraste de formatos de junio.
            controls.append(dict(id=k,titulo=r["titulo"],sector=sector,estado_catalogo=sector_class(k),
                    articulos=len(group),rotulos_distintos=len({a["clave"] for a in group}),
                    primer_articulo=group[0]["articulo"] if group else "",ultimo_articulo=group[-1]["articulo"] if group else "",
                    fin_articulado=endmarker[:130],sha256_texto=hashlib.sha256(f.read_bytes()).hexdigest(),
                    unidades_paginas=raw.count("\f") if not markdown else "",documento=f.name))
    writecsv(out/"control_segmentacion.csv",controls)
    writecsv(out/"incidencias_segmentacion.csv",issues,["id","articulo","pagina","linea","incidencia","muestra"])
    if opt.historico:writecsv(BASE/"datos/sectores.csv",sectors)
    print(len(controls),sum(r["articulos"] for r in controls),"colisiones",len(issues))
    print("Sin artículos",[(r["id"],r["titulo"]) for r in controls if not r["articulos"]])
    print("Sin frontera",[(r["id"],r["ultimo_articulo"]) for r in controls if not r["fin_articulado"]])

if __name__=="__main__":main()

