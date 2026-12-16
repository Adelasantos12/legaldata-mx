"""Contraste independiente de 42 direcciones en los textos oficiales y de sus atribuciones por artículo."""
import csv
import itertools
import re
import unicodedata
from collections import Counter
from catalogo import BASE, CDPD, get_catalog, writecsv
from segmentar import readtable

def reduced(s):
    return " ".join(re.findall(r"[a-z0-9]+","".join(x for x in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(x))))

def contents(raw):
    # Localizar de forma independiente el artículo 1 original y el encabezado de transitorios.
    start=re.search(r"(?m)^\s*(?:Artículo|ART[IÍ]CULO) 1(?:[oº°])?\s*[.\-]",raw)
    assert start
    t=raw[start.start():]
    end=re.search(r"(?mi)^[ \t]*(?:ART[IÍ]CULOS?[ \t]+)?T[ \t]*R[ \t]*A[ \t]*N[ \t]*S[ \t]*I[ \t]*T[ \t]*O[ \t]*R[ \t]*I[ \t]*O[ \t]*S?[ .]*\r?$",t)
    assert end
    return t[:end.start()]

def main():
    out=BASE/"resultados/diciembre";laws={r["id"]:r for r in get_catalog()}
    recorded=readtable(out/"evidencia_CDPD.csv")
    counts=Counter((r["ley_origen"],r["ley_destino"]) for r in recorded)
    review=[];excluded=[]
    for src in sorted(CDPD):
        raw=(BASE/"fuentes/textos_pdf"/(src+".txt")).read_text()
        law=contents(raw)
        text=reduced(law)
        for dst in sorted(CDPD-{src}):
            title=reduced(laws[dst]["titulo"])
            pat=r"(?<![a-z0-9])"+re.escape(title)+r"(?![a-z0-9])"
            independent=0
            for m in re.finditer(pat,text):
                before=text[max(0,m.start()-90):m.start()].strip();after=text[m.end():m.end()+85].strip()
                exclusion=""
                if dst=="199" and re.match(r"superior\b",after):exclusion="Ley General de Educación Superior"
                if re.search(r"reglamentos?(?: interiores?)? (?:de la|del)$",before):exclusion="referencia al reglamento"
                if exclusion:excluded.append({"origen":src,"destino":dst,"motivo":exclusion,"contexto":before+" ["+title+"] "+after})
                else:independent+=1
            n=counts[src,dst]
            review.append({"origen":src,"destino":dst,"menciones_lectura_independiente":independent,"menciones_extractor":n,
                           "coincide_presencia":int(bool(n)==bool(independent)),"coincide_frecuencia":int(n==independent)})
    writecsv(out/"control_42_direcciones_CDPD.csv",review)
    writecsv(out/"exclusiones_control_CDPD.csv",excluded,["origen","destino","motivo","contexto"])
    print("42 direcciones",sum(r["coincide_presencia"] for r in review),"coinciden en presencia",sum(r["coincide_frecuencia"] for r in review),"en frecuencia")
    print([r for r in review if not r["coincide_frecuencia"]])
if __name__=="__main__":main()

