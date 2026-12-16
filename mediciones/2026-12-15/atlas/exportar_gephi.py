"""Genera grafos GEXF con atributos analíticos y coordenadas circulares. Python estándar."""
import argparse
import base64
import gzip
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

NS = "http://www.gexf.net/1.2draft"
VIZ = NS + "/viz"
ET.register_namespace("",NS)
ET.register_namespace("viz",VIZ)
def tag(s):
    return "{%s}%s" % (NS,s)

def disposicion(grupos, radio):
    coords={}
    for lista, r in zip(grupos,radio):
        for i,k in enumerate(lista):
            a=math.tau*i/max(len(lista),1)-math.pi/2
            coords[k]=(round(r*math.cos(a),3),round(-r*math.sin(a),3))
    return coords

def escribir(path, nodos, aristas, grupos, radios, dirigido, titulo):
    posiciones=disposicion(grupos,radios)
    if set(posiciones)!=set(nodos) or len(posiciones)!=sum(map(len,grupos)):
        raise ValueError("Partición incorrecta")
    xml=ET.Element(tag("gexf"),version="1.2")
    meta=ET.SubElement(xml,tag("meta"))
    ET.SubElement(meta,tag("creator")).text="NormTrace · Adela Santos"
    ET.SubElement(meta,tag("description")).text=titulo+" · Corte 2026-12-15"
    graph=ET.SubElement(xml,tag("graph"),mode="static",defaultedgetype="directed" if dirigido else "undirected")
    atributos=[]
    for tipo,filas in (("node",[v[3] for v in nodos.values()]),("edge",[e[3] for e in aristas])):
        claves=dict.fromkeys(k for f in filas for k in f)
        tipos={}
        if claves:
            cont=ET.SubElement(graph,tag("attributes"),{"class":tipo})
            for k in claves:
                ejemplo=next(f[k] for f in filas if k in f)
                t="integer" if type(ejemplo) is int else "double" if type(ejemplo) is float else "string"
                tipos[k]=(str(len(tipos)),t)
                ET.SubElement(cont,tag("attribute"),id=tipos[k][0],title=k,type=t)
        atributos.append(tipos)
    def valores(el,datos,tipo):
        if datos:
            cont=ET.SubElement(el,tag("attvalues"))
            for k,v in datos.items():
                ET.SubElement(cont,tag("attvalue"),{"for":atributos[tipo][k][0],"value":str(v)})
    ns=ET.SubElement(graph,tag("nodes"))
    for k,(label,color,size,attrs) in nodos.items():
        n=ET.SubElement(ns,tag("node"),id=k,label=label)
        valores(n,attrs,0)
        x,y=posiciones[k]
        ET.SubElement(n,"{%s}color"%VIZ,dict(zip("rgb",[str(int(color[i:i+2],16)) for i in (1,3,5)])))
        ET.SubElement(n,"{%s}position"%VIZ,x=str(x),y=str(y),z="0")
        ET.SubElement(n,"{%s}size"%VIZ,value=str(size))
        ET.SubElement(n,"{%s}shape"%VIZ,value="diamond" if attrs["modo"] in {"Disposición","Artículo"} else "disc")
    es=ET.SubElement(graph,tag("edges"))
    for i,(a,b,peso,attrs) in enumerate(aristas):
        if a not in nodos or b not in nodos:
            raise ValueError((a,b))
        el=ET.SubElement(es,tag("edge"),id=str(i),source=a,target=b,weight=str(peso))
        valores(el,attrs,1)
    ET.ElementTree(xml).write(path,encoding="utf-8",xml_declaration=True)
    return [len(nodos),len(aristas)]

def generar(raiz):
    path=raiz/"gephi"
    path.mkdir(exist_ok=True)
    html=(raiz/"red_federal.html").read_text()
    b64=re.search(r'<script id="datos"[^>]*>([^<]+)</script>',html)[1]
    d=json.loads(gzip.decompress(base64.b64decode(b64)))
    u=json.loads((raiz/"actores/datos.json").read_text())
    leyes=d["nodes"]
    lut={v[0]:i for i,v in enumerate(leyes)}
    def ley(i):
        r=leyes[i]
        return (r[1],d["colors"][r[3]],4,{"modo":"Ley","sector":d["sectors"][r[3]],"catalogo":r[0]})
    def orden(i):
        return leyes[i][3],leyes[i][0]
    totales={}
    for nombre,ids in [("federales",list(range(len(leyes)))),("discapacidad",d["cohort"])]:
        incluidos=set(ids)
        rr=[(a,b,rows) for a,b,rows in d["edges"] if a in incluidos and b in incluidos]
        nodos={"L"+leyes[i][0]:ley(i) for i in sorted(ids,key=orden)}
        aristas=[("L"+leyes[a][0],"L"+leyes[b][0],len(rows),{"menciones":sum(r[2] for r in rows)}) for a,b,rows in rr]
        f="leyes-"+nombre+".gexf"
        totales[f]=escribir(path/f,nodos,aristas,[list(nodos)],[max(140,len(ids)*3)],True,"Leyes y remisiones. Peso en artículos distintos")
        arti={}
        citadas=sorted({b for _,b,_ in rr},key=orden)
        nd={"L"+leyes[i][0]:ley(i) for i in citadas}
        ed=[]
        for a,b,rows in rr:
            for art,p,m in rows:
                r=leyes[a]
                k="A"+r[0]+"_"+art
                arti[k]=(*orden(a),art)
                nd[k]=(r[2]+" · art. "+art,d["colors"][r[3]],2,{"modo":"Artículo","sector":d["sectors"][r[3]],"catalogo":r[0],"articulo":art})
                ed.append((k,"L"+leyes[b][0],1,{"menciones":m,"pagina":p}))
        f="articulos-"+nombre+".gexf"
        totales[f]=escribir(path/f,nd,ed,[sorted(arti,key=arti.get),["L"+leyes[i][0] for i in citadas]],[max(190,len(arti)*.7),max(95,len(arti)*.36)],True,"Artículos citantes y ordenamientos citados. Incidencias binarias")
    actor_order=sorted(u["actores"],key=lambda a:(u["actores"][a][1],u["actores"][a][0]))
    nd={}
    for a in actor_order:
        t=next(t for t in u["medidas"] if t["actor"]==a)
        nd[a]=(t["nombre"],"#215b66",6,{"modo":"Actor","clase":t["tipo"],"puntuacion":float(t["base"]),"titularidades":t["T"]})
    mand=sorted(u["mandatos"],key=lambda m:(orden(lut[m["ley"]]),int(m["articulo"]),m["id"]))
    for m in mand:
        r=leyes[lut[m["ley"]]]
        nd[m["id"]]=(r[2]+" "+m["articulo"]+" · "+m["accion"],d["colors"][r[3]],5,{"modo":"Disposición","sector":d["sectors"][r[3]],"catalogo":m["ley"],"localizador":"Art. "+m["articulo"]+" "+m["parte"],"verbos":m["verbos"],"modalidad":m["modo"],"markdown":m["fuente_md"]})
    ed=[(p["actor"],p["mandato"],p["base"],{"rol":u["roles"][p["rol"]],"codigo_rol":p["rol"],"binario":p["binario"],"sin_peso_verbal":float(p["sin_peso_verbal"])}) for p in u["vinculos"]]
    f="mandatos-discapacidad.gexf"
    totales[f]=escribir(path/f,nd,ed,[actor_order,[m["id"] for m in mand]],[235,138],False,"Participación jurídica por disposición. Peso analítico y rol explícito")
    de=u["dependencias"]
    nd={"L"+leyes[i][0]:ley(i) for i in sorted(range(len(leyes)),key=orden)}
    kk=list(nd)
    nd.update({k:(v,"#24485c",7,{"modo":"Dependencia","catalogo":k}) for k,v in de.items()})
    ed=[("L"+a,b,len(rows),{"menciones":sum(x[2] for x in rows)}) for a,b,rows in u["pares"]]
    f="dependencias-leyes.gexf"
    totales[f]=escribir(path/f,nd,ed,[kk,list(de)],[800,370],False,"Leyes y menciones de dependencias. Peso en artículos distintos")
    return totales

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--atlas",type=Path,default=Path(__file__).resolve().parent)
    print(json.dumps(generar(p.parse_args().atlas),ensure_ascii=False,indent=2))

