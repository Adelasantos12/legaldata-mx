"""Conciliar el catálogo oficial y el listado preservado al corte, usando la identidad por instrumento."""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

BASE=Path(__file__).resolve().parents[1]
CATALOG_URL="https://www.diputados.gob.mx/LeyesBiblio/index.htm"
CDPD={"109","126","173","199","206","215","236"}
REVISADOS={"001","003","007","010","013","046","061","061A","065","079","115","145","156","220","232","315","315A","A-CINE","A-CAFE"}

def plain(s):
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))))

def writecsv(file, rows, fields=None):
    rows=list(rows)
    with Path(file).open("w",encoding="utf-8-sig",newline="") as fh:
        out=csv.DictWriter(fh, fieldnames=fields or list(rows[0]))
        out.writeheader()
        out.writerows(rows)

class Catalog(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row=None
        self.rows=[]
    def handle_starttag(self,tag,attrs):
        if tag=="tr":
            self.row=[[],[]]
        if self.row is not None and tag=="a" and "href" in dict(attrs):
            self.row[1].append(urljoin(CATALOG_URL,dict(attrs)["href"]))
    def handle_data(self,data):
        if self.row is not None and data.strip():
            self.row[0].append(" ".join(data.split()))
    def handle_endtag(self,tag):
        if tag=="tr" and self.row is not None:
            self.rows.append(self.row)
            self.row=None

def get_catalog():
    parsed=Catalog()
    parsed.feed((BASE/"datos/catalogo_oficial.html").read_text())
    website=[(t,l) for t,l in parsed.rows if t and re.fullmatch(r"\d{3}[A-Z]?|A",t[0])]
    supplied=json.loads((BASE/"datos/listado_aportado.json").read_text())
    assert len(website)==len(supplied)==322
    result=[]
    for (text,links), supplied_row in zip(website,supplied):
        num=supplied_row["num"]
        f=supplied_row["fields"]
        assert num==text[0] and plain(f[0]) in plain(" ".join(text[1:])), (num,f[0],text)
        comp=lambda s:re.sub(r"[^a-z0-9]","",plain(s))
        assert comp(" ".join(f))==comp(" ".join(text[1:])), (num, f, text)
        if num=="A":
            num="A-CINE" if "Cinematograf" in f[0] else "A-CAFE"
        pdf=next(k for k in links if urlparse(k).path.lower().endswith(".pdf"))
        mobile=next((k for k in links if k!=pdf and urlparse(k).path.lower().endswith(".pdf")),"")
        dates=re.findall(r"\d\d/\d\d/\d{4}"," ".join(f))
        pub=next(x for x in f[1:] if x.startswith("DOF "))
        result.append(dict(id=num,titulo=f[0],publicacion=pub[4:],registro_catalogo=" | ".join(f[1:]),pdf=pdf,
                           ficha=next((k for k in links if ".htm" in k),CATALOG_URL),movil=mobile,
                           discapacidad=int(num in CDPD),lote_19=int(num in REVISADOS)))
    return result

if __name__=="__main__":
    rows=get_catalog()
    writecsv(BASE/"datos/catalogo.csv",rows)
    print(json.dumps([[r["id"],r["pdf"]] for r in rows if r["lote_19"] or r["discapacidad"]]))

