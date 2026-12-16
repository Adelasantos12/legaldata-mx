"""Crear Markdown paginado. Cada página se coteja con el texto Poppler después de normalizar espacios."""
import csv
import hashlib
import html
import itertools
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse
from catalogo import BASE,get_catalog,writecsv,plain
from segmentar import HEAD, readtable,sector_class,segments

CUT="2026-12-15"
DIR=BASE/"boveda"/CUT
SPECIAL={"003":"Actualización de cantidades","079":"Modificación de la tarifa arancelaria",
         "061A":"Aviso de abrogación futura de la Ley de Ingresos de 2026","315A":"Aviso de abrogación futura del PEF 2026",
         "A-CINE":"Abrogación según el catálogo","A-CAFE":"Abrogación según el catálogo","005":"Notificación de sentencia y transición gradual"}
EFFECT={"046":"2026-11-05","232":"2026-10-24","061":"2027-01-01","315":"2027-01-01","061A":"2027-01-01","315A":"2027-01-01"}
def iso(date):return "-".join(date.replace("-","/").split("/")[::-1]) if date else None
def digest(s):return hashlib.sha256(s).hexdigest()
def normws(s):return " ".join(s.split())
def gitblob(s):return hashlib.sha1(f"blob {len(s)}\0".encode()+s).hexdigest()
def stable_name(r):
    short=Path(urlparse(r["pdf"]).path).stem
    return r["id"]+"_"+short+".md"
def published(s):
    # La ordenanza conserva el intervalo de publicación que reporta Diputados.
    if " al " in s:return s
    return iso(s)
def provenance(r,raw):
    f0=raw.split("\f",1)[0]
    detail=r["registro_catalogo"]
    dates=re.findall(r"(?<!\d)(\d{2}/\d{2}/\d{4})(?!\d)",detail)
    last=iso(dates[-1]) if len(dates)>1 else None
    typ=SPECIAL.get(r["id"])
    if not typ:
        if "Sentencia SCJN" in detail:typ="Sentencia o notificación según catálogo"
        elif "Sin reforma" in detail:typ="Publicación original"
        else:typ="Último acto según catálogo"
    if "Sin reforma" in detail:last=published(r["publicacion"])
    last_reform=re.search(r"(?i)[úu]ltima[s]?\s+reforma[s]?\s+(?:publicada[s]?\s+(?:en el\s+)?)?DOF\s+(\d{2}[-/]\d{2}[-/]\d{4})",f0)
    return (last,typ,iso(last_reform[1]) if last_reform else None)

def render(r,raw,meta,marks):
    date,typ,ref=provenance(r,raw); k=r["id"]
    notes=[]
    if k=="003":notes.append("El catálogo registra 07/10/1889. La portada precisa publicación por entregas del 7 de octubre al 13 de diciembre de 1889.")
    if k in {"061A","315A"}:notes.append("El aviso de transición procede del catálogo y del instrumento del ejercicio siguiente.")
    if k=="A-CINE":notes.append("El catálogo consigna abrogación el 22/05/2026. La portada del PDF conserva la leyenda TEXTO VIGENTE.")
    if k=="061":notes.append("El transitorio primero fija el 01/07/2027 para el artículo 25, fracción XIX.")
    if k=="005":notes.append("Aplicación gradual según territorio y declaratoria. La fecha límite del catálogo es 01/04/2027.")
    y={"id_catalogo":k,"titulo":r["titulo"],"corte_documental":CUT,"jurisdiccion":"México · federal",
       "publicacion_original_segun_catalogo":published(r["publicacion"]),"fecha_ultimo_acto_catalogo":date,
       "tipo_ultimo_acto_catalogo":typ,"ultima_reforma_identificada_en_portada":ref,"fecha_efecto_declarada_si_aplica":EFFECT.get(k),
       "clasificacion_para_medicion":sector_class(k),"fuente_oficial":r["pdf"],"ficha":r["ficha"],
       "sha256_pdf":meta["sha256_pdf"],"sha256_texto_extraido":meta["sha256_txt"],"paginas_pdf":int(meta["paginas_pdf"]),
       "nota_catalogo":r["registro_catalogo"],"observaciones":notes}
    out=["---",*(key+": "+json.dumps(v,ensure_ascii=False) for key,v in y.items()),"---","", "# "+r["titulo"],""]
    gline=0;audit=[]
    blocks=raw.split("\f")
    if blocks and not blocks[-1].strip():blocks.pop()
    for p,block in enumerate(blocks,1):
        # Se mantiene cada línea con texto. El comentario guarda el membrete para poder reconstruir la página.
        frag=block.splitlines();ncut=0
        for i,ln in enumerate(frag[:14]):
            if "secretaria de servicios parlamentarios" in plain(ln):
                ncut=i+1;break
        header=normws(" ".join(frag[:ncut]));out.extend([f"<!-- Página PDF {p} -->",""])
        if header:out.extend(["<!-- Membrete PDF: "+html.escape(header,quote=False)+" -->",""])
        table=False
        for i,ln in enumerate(frag):
            gline+=1
            if i<ncut:continue
            t=ln.strip();label=marks.get(gline)
            is_row=bool(t and (re.search(r"\S[ ]{3,}\S",t) or (table and re.search(r"^\s{9,}\S",ln) and not label)))
            if label or not is_row:
                if table:out.extend(["```",""]);table=False
            if not t:
                if out[-1]!="":out.append("")
                continue
            if label:
                source=t.lstrip('“"');h=HEAD.match(source)
                if k=="170" and source.startswith("Artículos 135.-"):h=re.match(r"^(Artículos 135)(.*)$",source)
                if k=="273" and h is None:h=re.match(r"^ARTICULO (PRIMERO|SEGUNDO|TERCERO|CUARTO)(.*)$",source)
                if h is None:raise ValueError((k,p,gline,t,label))
                rest=h[2]; punct=re.match(r"^[\s.º°):–\-]*",rest).end()
                body=rest[punct:];prefix=t[:len(t)-len(body)] if body else t
                out.extend(["","## Artículo "+label,"<!-- Rótulo PDF: "+html.escape(prefix.rstrip(),quote=False)+" -->",""])
                if body:out.append(body.rstrip())
            elif re.fullmatch(r"(?:art[ií]culos?[\s]+)?transitorios?[.: ]*",t,re.I):
                out.extend(["","## "+t,""])
            elif is_row:
                if not table:out.append("```text");table=True
                out.append(ln.rstrip())
            else:out.append(t)
        if table:out.append("```")
        out.append("")
        audit.append(digest("".join(block.split()).encode()))
    return "\n".join(out).replace("\n\n\n","\n\n").strip()+"\n",audit,y

def verify_pages(md,expected):
    pages=re.split(r"(?m)^<!-- Página PDF (\d+) -->\s*$",md)
    nums=[int(x) for x in pages[1::2]];assert nums==list(range(1,len(expected)+1))
    for p,t in zip(nums,pages[2::2]):
        rec=[];lines=t.splitlines()
        for i,ln in enumerate(lines):
            if ln in ("```text","```"):continue
            if ln.startswith("## "):
                if i+1<len(lines) and lines[i+1].startswith("<!-- Rótulo PDF: "):continue
                ln=ln[3:]
            if ln.startswith("<!-- Rótulo PDF: ") or ln.startswith("<!-- Membrete PDF: "):
                ln=html.unescape(ln.split(": ",1)[1][:-4])
            rec.append(ln)
        assert digest("".join("\n".join(rec).split()).encode())==expected[p-1],("Diferencia en página",p)

def convert_one(args):
    r,h=args
    k=r["id"];raw=(BASE/"fuentes/textos_pdf"/(k+".txt")).read_bytes()
    assert digest(raw)==h["sha256_txt"]
    group,errors,end=segments(raw.decode(),False,k)
    if errors: raise ValueError((k,errors[:2]))
    text,audit,ym=render(r,raw.decode(),h,{a["desde"]:a["articulo"] for a in group});payload=text.encode();name=stable_name(r)
    try:verify_pages(text,audit)
    except AssertionError as e:raise ValueError((k,str(e))) from e
    path=DIR/name;path.write_bytes(payload)
    record=dict(id=k,titulo=r["titulo"],archivo="boveda/"+CUT+"/"+name,
                     fecha_corte=CUT,publicacion_original=ym["publicacion_original_segun_catalogo"],
                     fecha_ultimo_acto=ym["fecha_ultimo_acto_catalogo"],tipo_ultimo_acto=ym["tipo_ultimo_acto_catalogo"],
                     ultima_reforma_en_portada=ym["ultima_reforma_identificada_en_portada"],
                     efecto_transitorio=ym["fecha_efecto_declarada_si_aplica"],estado_documental=sector_class(k),
                     fuente_pdf=r["pdf"],ficha=r["ficha"],paginas_verificadas=len(audit),sha256_pdf=h["sha256_pdf"],
                     sha256_texto=h["sha256_txt"],sha256_md=digest(payload),git_blob=gitblob(payload),bytes_md=len(payload))
    return record

def main():
    from concurrent.futures import ProcessPoolExecutor
    DIR.mkdir(parents=True,exist_ok=True)
    h={r["id"]:r for r in readtable(BASE/"datos/huellas_fuentes.csv")}
    rows=get_catalog()
    with ProcessPoolExecutor(max_workers=3) as pool:
        manifest=list(pool.map(convert_one,[(r,h[r["id"]]) for r in rows],chunksize=2))
    assert len(manifest)==322 and len(set(r["archivo"] for r in manifest))==322
    writecsv(BASE/"datos/manifiesto_markdown.csv",manifest)
    print(len(manifest),sum(x["paginas_verificadas"] for x in manifest),sum(x["bytes_md"] for x in manifest))
if __name__=="__main__":main()

