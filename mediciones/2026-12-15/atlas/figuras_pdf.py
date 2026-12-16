"""Produce 14 láminas vectoriales a partir del mismo archivo de datos que usa el mapa interactivo."""
import base64
import gzip
import json
import math
import re
import textwrap
from collections import Counter
from pathlib import Path
from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

HERE=Path(__file__).resolve().parent
W,H=landscape(A4)
ink="#18383b"; muted="#476469"; rule="#cddad4"; green="#00645b"
def line(c,x,y,s,size=10,font="Helvetica",color=ink):
    c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,y,s)
def wrapped(c,x,y,s,width,size=9,leading=12,col=muted):
    words=s.split();cur=""
    for w in words+[""]:
        proposal=(cur+" "+w).strip()
        if w and stringWidth(proposal,"Helvetica",size)<=width:
            cur=proposal;continue
        if cur:line(c,x,y,cur,size,color=col);y-=leading
        cur=w
    return y
def number(v):return f"{v:,}"
def build():
    html=(HERE/"red_federal.html").read_text()
    packed=re.search(r'<script id="datos" type="application/octet-stream">([^<]+)</script>',html)[1]
    d=json.loads(gzip.decompress(base64.b64decode(packed))); nodes=d["nodes"]; edges=d["edges"]
    palette=[HexColor(p) for p in d["colors"]];sector=d["sectors"];group=set(d["cohort"])
    c=Canvas(str(HERE/"atlas_remisiones_2026-12-15.pdf"),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle("NormTrace | Red de remisiones federales | 15 de diciembre de 2026");c.setAuthor("Adela Santos · NormTrace")
    special={"109":[.13,.21],"126":[.13,.70],"173":[.38,.66],"199":[.54,.30],"206":[.89,.78],"215":[.22,.40],"236":[.74,.57]}
    sector_shorts=["Administración pública","Desarrollo social y derechos humanos","Economía, comercio y empresa","Educación, ciencia, cultura y deporte","Hacienda, finanzas y fisco","Infraestructura, comunicaciones y transporte","Justicia y sistema penal","Medio ambiente, territorio y recursos naturales","Relaciones internacionales, migración y asuntos exteriores","Salud","Seguridad y defensa","Trabajo y seguridad social"]
    for page,kind in enumerate(["federal","discapacidad"]+list(range(12)),1):
        scoped=isinstance(kind,int);cohort=kind=="discapacidad"
        title=sector[kind] if scoped else "Discapacidad" if cohort else "Red federal de remisiones"
        if scoped:
            items=[e for e in edges if nodes[e[0]][3]==kind]; ids={i for i,n in enumerate(nodes) if n[3]==kind}
            ids.update(b for a,b,r in items)
        elif cohort:items=[e for e in edges if {e[0],e[1]}<=group];ids=group.copy()
        else:items=edges;ids=set(range(len(nodes)))
        c.bookmarkPage("vista"+str(page));c.addOutlineEntry(title,"vista"+str(page),0)
        line(c,31,H-29,"NormTrace",12,"Helvetica-Bold",green)
        c.setFont("Helvetica",9);c.setFillColor(HexColor(muted));c.drawRightString(W-31,H-29,"México federal  /  15 de diciembre de 2026")
        size=min(33,710*33/max(1,stringWidth(title,"Times-Roman",33)))
        line(c,30,H-72,title,size,"Times-Roman")
        description=("Remisiones emitidas por las leyes del sector, incluidos sus destinos en otras macromaterias." if scoped else
                     "Remisiones nominales entre las siete leyes de la cohorte de discapacidad." if cohort else "Los colores identifican las doce macromaterias. La flecha llega al ordenamiento citado.")
        line(c,31,H-94,description,10,color=muted)
        c.setStrokeColor(HexColor(rule));c.line(31,H-106,W-31,H-106);c.line(31,103,W-31,103);c.line(598,117,598,H-120)
        paths=Counter();indeg=Counter();outdeg=Counter()
        for a,b,rows in items:paths[a]+=1;paths[b]+=1;indeg[b]+=1;outdeg[a]+=1
        total=sum(len(rs) for _,_,rs in items);mentions=sum(r[2] for _,_,rs in items for r in rs);cross=sum(len(rs) for a,b,rs in items if nodes[a][3]!=nodes[b][3])
        x0,y0=43,122;gw,gh=535,347; pos={};radii={}
        for i in ids:
            if cohort:nx,ny=special[nodes[i][0]]
            else:nx=(nodes[i][4]+1.14)/2.28;ny=(-nodes[i][5]+1.1)/2.2
            pos[i]=(x0+nx*gw,y0+ny*gh)
            radii[i]=min(8.8,2.3+.48*math.sqrt(paths[i])) if not cohort else 5.3+.42*math.sqrt(paths[i])
        pairs={(a,b) for a,b,_ in items}
        for a,b,rows in sorted(items,key=lambda e:len(e[2])):
            x1,y1=pos[a];x2,y2=pos[b];dx=x2-x1;dy=y2-y1;length=math.hypot(dx,dy)
            if length<1:continue
            offset=min(18,length*.14) if (b,a) in pairs else 0
            cx=(x1+x2)/2-dy/length*offset;cy=(y1+y2)/2+dx/length*offset
            ang=math.atan2(y2-cy,x2-cx);end=(x2-(radii[b]+.8)*math.cos(ang),y2-(radii[b]+.8)*math.sin(ang))
            c.setStrokeColor(palette[nodes[a][3]] if cohort or scoped else HexColor("#587b77"));c.setFillColor(palette[nodes[a][3]] if cohort or scoped else HexColor("#587b77"))
            opacity=.72 if cohort else .36 if scoped else .18
            c.setStrokeAlpha(opacity);c.setFillAlpha(opacity)
            c.setLineWidth(min(3,.36+math.log2(1+len(rows))*(.51 if cohort else .28)))
            path=c.beginPath();path.moveTo(x1,y1);path.curveTo(x1+(cx-x1)*2/3,y1+(cy-y1)*2/3,end[0]+(cx-end[0])*2/3,end[1]+(cy-end[1])*2/3,*end);c.drawPath(path)
            arrow=5.8 if cohort else 3.3 if scoped else 2.4
            head=c.beginPath();head.moveTo(*end);head.lineTo(end[0]-arrow*math.cos(ang-.48),end[1]-arrow*math.sin(ang-.48));head.lineTo(end[0]-arrow*math.cos(ang+.48),end[1]-arrow*math.sin(ang+.48));head.close();c.drawPath(head,fill=1,stroke=0)
        c.setStrokeAlpha(1);c.setFillAlpha(1)
        for i in sorted(ids,key=lambda i:paths[i]):
            x,y=pos[i];c.setFillColor(palette[nodes[i][3]])
            c.setStrokeColor(HexColor(ink) if scoped and nodes[i][3]==kind else white);c.setLineWidth(.75 if scoped and nodes[i][3]==kind else .52)
            c.circle(x,y,radii[i],stroke=1,fill=1)
        if cohort:
            simple={"109":"Vivienda","126":"Seguro Social","173":"Trabajo","199":"Educación","206":"Movilidad y Seguridad Vial","215":"Salud","236":"Inclusión de las Personas con Discapacidad"}
            for i in sorted(ids):
                x,y=pos[i];label=simple[nodes[i][0]];tw=stringWidth(label,"Helvetica-Bold",8.5);xx=max(36,min(585-tw,x-tw/2))
                line(c,xx,y+10,label,8.5,"Helvetica-Bold")
        side=616; yy=H-138
        measures=[(sum(n[3]==kind for n in nodes),"leyes del sector")] if scoped else [(len(ids),"leyes en esta vista")]
        measures += [(len(items),"conexiones dirigidas ley a ley"),(total,"vínculos artículo a ley"),(mentions,"menciones nominales")]
        for value,label in measures:
            line(c,side,yy,number(value),22,"Times-Bold");line(c,side,yy-13,label,9,color=muted);yy-=46
        yy-=1;line(c,side,yy,"Lectura de la vista",12,"Times-Bold");yy-=18
        info=(f"{number(cross)} de {number(total)} vínculos cruzan de sector ({100*cross/total:.1f} %). El borde oscuro distingue las leyes del sector de origen." if scoped else
              "Siete de los 21 pares tienen una remisión en al menos un sentido. Vivienda está aislada en esta cohorte." if cohort else
              "3,236 de los 5,626 vínculos cruzan de sector (57.52 %). El componente principal reúne 302 leyes. Otras 13 quedan aisladas.")
        yy=wrapped(c,side,yy,info,188,9,12)-9
        top=indeg.most_common(1)
        if top:
            name=nodes[top[0][0]][2];yy=wrapped(c,side,yy,f"{name} recibe remisiones de {top[0][1]} leyes distintas en esta vista.",188,9,12)
        line(c,31,88,"Sectores",9,"Helvetica-Bold")
        for j,lab in enumerate(sector_shorts):
            col=j//3;row=j%3;x=32+col*198;y=71-row*17
            c.setFillColor(palette[j]);c.circle(x+3,y+2.8,3.4,fill=1,stroke=0)
            fs=min(7.9,180*7.9/stringWidth(lab,"Helvetica",7.9));line(c,x+10,y,lab,fs,color=muted)
        line(c,31,17,"Fuente: articulado ordinario de la bóveda federal al corte. El grosor de las flechas representa artículos distintos de origen.",7.4,color=muted)
        c.setFont("Helvetica",8);c.setFillColor(HexColor(muted));c.drawRightString(W-31,17,f"{page} / 14")
        c.showPage()
    c.save()
if __name__=="__main__":build()

