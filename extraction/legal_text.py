"""Frozen title matching and segmentation rules. Selected from the extraction used for the 2026-12-15 corpus."""

import bisect
import html
import re
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache

def plain(s):
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))))

def restore(md):
    pieces=re.split(r'(?m)^<!-- Página PDF (\d+) -->\s*$', md)
    pages=[]
    for text in pieces[2::2]:
        rec=[]
        lines=text.splitlines()
        for i,ln in enumerate(lines):
            encabezado=ln.startswith('## ') and i+1<len(lines) and lines[i+1].startswith('<!-- Rótulo PDF: ')
            if ln in ('```','```text') or encabezado:
                continue
            if ln.startswith('<!-- Rótulo PDF: ') or ln.startswith('<!-- Membrete PDF: '):
                ln=html.unescape(ln.split(': ',1)[1][:-4])
            elif ln.startswith('## '):
                ln=ln[3:]
            rec.append(ln)
        pages.append('\n'.join(rec))
    return '\f'.join(pages)+'\f'

SUFFIX=r"(?:bis|ter|qu[aá]ter|quaterdecies|quinquies|quintus|sexies|sextus|septies|septimus|octies|octavus|nonies|nonus|decies|decimus|undecies|duodecies|terdecies|quaterdecies|quindecies|sexdecies|septendecies|octodecies|novodecies|vicies)"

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
