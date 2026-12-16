"""Medir incidencias artículo-instrumento a partir de nombres explícitos, con pasaje de respaldo."""
import argparse
import bisect
import csv
import hashlib
import itertools
import json
import re
import unicodedata
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path

from catalogo import BASE, CDPD, get_catalog, writecsv
from segmentar import keynum,readtable

WORD=re.compile(r"[^\W_]+",re.UNICODE)
END="__destinos__"
BRIDGE=re.compile(r"(?:reglamentos?|reglamentos? interiores?|reglamentos? interiores? de aplicacion)\s+(?:de|del)(?:\s+la)?$")
SUBNACIONAL=re.compile(r"^(?:del estado (?:de|libre)|de la ciudad de mexico|del distrito federal)")
ARTNO=r"\d{1,4}(?:[oº°])?(?:[-–][A-ZÑ]{1,2}\b)?(?:\s+(?:[Bb][Ii][Ss]|[Tt][Ee][Rr]|[Qq][Uu][ÁáAa][Tt][Ee][Rr])(?:\s+\d{1,3})?)?"
EXTERNAL=re.compile(r"(?<!\w)art[íi]culos?\s+("+ARTNO+r"(?:\s*(?:,| y | e | al? )\s*"+ARTNO+r")*)\s*(?:,?\s*(?:fracci[oó]n(?:es)?|p[aá]rrafo(?:s)?|inciso(?:s)?|apartado(?:s)?|numeral(?:es)?)\b(?:(?!\bart[íi]culos?\b)[^.;]){0,100})?,?\s+(?:de la|del|de los|de las|de)\s*$",re.I)
LOCAL=re.compile(r"(?<!\w)art[íi]culos?\s+("+ARTNO+r"(?:\s*(?:,| y | e | al? )\s*"+ARTNO+r")*)\s*(?:,?\s*(?:fracci[oó]n(?:es)?|p[aá]rrafo(?:s)?|inciso(?:s)?|apartado(?:s)?)\b(?:(?!\bart[íi]culos?\b)[^.;]){0,70})?,?\s+(?:de|del)\s+(?:(?:la|el)\s+)?(?:esta|este|presente|propia|propio)\s+(?:Ley|C[oó]digo|Reglamento|Decreto|Constituci[oó]n|Estatuto)\b",re.I)
NUMBER=re.compile(ARTNO,re.I)

@lru_cache(maxsize=180000)
def fold(token):
    return "".join(c for c in unicodedata.normalize("NFKD",token.casefold()) if not unicodedata.combining(c))

def tokens(text):
    return [fold(m[0]) for m in WORD.finditer(text)]

def labels(catalog):
    aliases=defaultdict(dict)
    def add(title,key,kind):
        chain=tuple(tokens(title))
        if chain and key not in aliases[chain]:aliases[chain][key]=kind
    for r in catalog:
        t=r["titulo"];base=t.split(" (")[0]
        add(base,r["id"],"título oficial")
        for old in re.findall(r'\(Antes\s+["“](.*?)["”]\)',r["registro_catalogo"],re.I):
            add(old,r["id"],"denominación anterior del catálogo")
    # Formas con designación única del instrumento. La extracción conserva la clase de coincidencia.
    for title,id in [("Constitución Federal","001"),("Constitución General de la República","001"),("Ley de Amparo","021")]:
        add(title,id,"forma breve documentada")
    trie={}
    for chain,ends in aliases.items():
        node=trie
        for word in chain:node=node.setdefault(word,{})
        node[END]=ends
    return trie,aliases

def locators(spec):
    if not spec:return []
    nums=[keynum(n[0]) for n in NUMBER.finditer(spec)]
    if re.search(r"\s+al?\s+",spec,re.I):
        if len(nums)==2 and all(n.isdigit() for n in nums) and 0<=int(nums[1])-int(nums[0])<=20:
            return [str(n) for n in range(int(nums[0]),int(nums[1])+1)]
        return []  # Un intervalo largo o alfanumérico se conserva literalmente en el archivo de menciones.
    return nums

def compact(s):return " ".join(s.split())

def get_text(a):
    text=[];starts=[];refs=[];pos=0
    for line,page,frag in a["lineas"]:
        starts.append(pos);refs.append((line,page));text.append(frag);pos+=len(frag)+1
    return " ".join(text),starts,refs

def classify(prev,nxt,ends,source):
    if len(ends)>1:return "título compartido",None,None
    t,kind=next(iter(ends.items()))
    if source==t:return "autorreferencia",t,kind
    if BRIDGE.search(" ".join(prev[-9:])):return "reglamento de la ley citada",t,kind
    if SUBNACIONAL.search(" ".join(nxt[:8])):return "calificador territorial",t,kind
    return "aceptada",t,kind

def edges_for(a,trie):
    text,starts,coords=get_text(a)
    if not text:return
    words=list(WORD.finditer(text));forms=[fold(m[0]) for m in words]
    i=0
    while i<len(forms):
        node=trie.get(forms[i])
        if node is None:
            i+=1;continue
        j=i+1;match=None
        while node is not None:
            if END in node:match=(j,node[END])
            if j>=len(forms):break
            node=node.get(forms[j]);j+=1
        if not match:
            i+=1;continue
        j,ends=match
        start=words[i].start();finish=words[j-1].end(); lpos=max(0,bisect.bisect_right(starts,start)-1)
        line,page=coords[lpos]
        status,t,kind=classify(forms[max(0,i-10):i],forms[j:j+8],ends,a["ley"])
        before=text[max(0,start-185):start]
        ext=EXTERNAL.search(before)
        art=ext[1] if ext else ""
        yield dict(ley_origen=a["ley"],articulo=a["articulo"],id_articulo=a["id"],ley_destino=t or "|".join(sorted(ends)),
                   pagina=page if page else "",linea=line,desde_articulo=start,hasta_articulo=finish,
                   expresion=text[start:finish],forma=kind or "ambigua",decision=status,
                   localizador_destino=art,claves_destino="|".join(locators(art)),
                   tipo="con localizador de artículo" if ext else "sin localizador de artículo reconocido",
                   pasaje=compact(text[max(0,start-122):min(len(text),finish+138)]))
        i=j
    for m in LOCAL.finditer(text):
        deictic=bool(re.search(r"\bpropi[oa]\s+(?:ley|código|codigo|reglamento|decreto|constitución|constitucion|estatuto)\b", m[0], re.I))
        for k in locators(m[1]):
            line,page=coords[max(0,bisect.bisect_right(starts,m.start())-1)]
            yield dict(ley_origen=a["ley"],articulo=a["articulo"],id_articulo=a["id"],ley_destino="" if deictic else a["ley"],
                       pagina=page if page else "",linea=line,desde_articulo=m.start(),hasta_articulo=m.end(),
                       expresion=m[0],forma="referencia anafórica" if deictic else "referencia interna explícita",decision="anáfora sin atribución" if deictic else "interna",localizador_destino=m[1],
                       claves_destino=k,tipo="referente por revisar" if deictic else "artículo interno explícito",pasaje=compact(text[max(0,m.start()-70):m.end()+85]))

MENTION_FIELDS=["ley_origen","articulo","id_articulo","ley_destino","pagina","linea","desde_articulo","hasta_articulo","expresion","forma","decision","localizador_destino","claves_destino","tipo","pasaje"]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("corte",choices=["junio","diciembre"]);cut=parser.parse_args().corte
    out=BASE/"resultados"/cut; nodes={r["id"]:r for r in readtable(out/"control_segmentacion.csv")}
    trie,aliases=labels(get_catalog())
    writecsv(out/"diccionario_titulos.csv",({"alias":" ".join(k),"destinos":"|".join(v),"clases":"|".join(v.values())} for k,v in sorted(aliases.items())))
    ordinary_ids=set();seen_keys=set();agg={};exc=[];artedges=[];cd=[];decisions=Counter()
    with (out/"articulado.jsonl").open() as infile,(out/"menciones.csv").open("w",encoding="utf-8-sig",newline="") as f:
        wr=csv.DictWriter(f,MENTION_FIELDS);wr.writeheader()
        for line in infile:
            a=json.loads(line);assert a["id"] not in ordinary_ids
            ordinary_ids.add(a["id"]);seen_keys.add((a["ley"],a["clave"]))
            for e in edges_for(a,trie):
                dec=e["decision"];decisions[dec]+=1;wr.writerow(e)
                src,t=a["ley"],e["ley_destino"]
                if dec=="aceptada" and t in nodes:
                    key=(a["id"],t)
                    z=agg.setdefault(key,{"ley_origen":src,"articulo":a["articulo"],"id_articulo":a["id"],"ley_destino":t,
                                      "menciones":0,"con_localizador":0,"por_titulo_oficial":0,"pagina_primera":e["pagina"],"linea_primera":e["linea"]})
                    z["menciones"]+=1;z["con_localizador"]+=bool(e["localizador_destino"]);z["por_titulo_oficial"]+=e["forma"]=="título oficial"
                    if src in CDPD and t in CDPD:cd.append(e)
                elif dec not in ("autorreferencia","interna"):
                    exc.append(e)
                if dec in ("aceptada","interna") and e["claves_destino"]:
                    for key in e["claves_destino"].split("|"):
                        artedges.append(dict(id_articulo=a["id"],ley_origen=src,ley_destino=t,clave_destino=key,
                                             tipo="interna" if dec=="interna" else "externa",pagina=e["pagina"],linea=e["linea"]))
    for e in artedges:e["destino_detectado"]=int((e["ley_destino"],e["clave_destino"]) in seen_keys)
    writecsv(out/"incidencias.csv",agg.values());writecsv(out/"anclas_articulo_destino.csv",artedges)
    writecsv(out/"revision_exclusiones.csv",exc,MENTION_FIELDS);writecsv(out/"evidencia_CDPD.csv",cd,MENTION_FIELDS)
    print(cut,decisions,len(agg),len(cd))
if __name__=="__main__":main()

