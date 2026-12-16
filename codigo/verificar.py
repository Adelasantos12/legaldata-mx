"""Reconciliar archivos, coordenadas de evidencia y resultados desde fuentes independientes."""
import csv
import hashlib
import itertools
import json
import random
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

from catalogo import BASE, CDPD, get_catalog, plain, writecsv
from convertir_markdown import CUT, digest, gitblob, verify_pages
from medir import get_text
from segmentar import readtable


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def main():
    aud = BASE/'auditoria'
    out = BASE/'resultados/diciembre'
    manifest = {r['id']:r for r in readtable(BASE/'datos/manifiesto_markdown.csv')}
    rec = {r['id']:r for r in readtable(BASE/'datos/huellas_fuentes.csv')}
    docs = {r['id']:r for r in get_catalog()}
    nod = {r['id']:r for r in readtable(out/'control_segmentacion.csv')}
    check(len(manifest)==322 and set(manifest)==set(rec)==set(docs)==set(nod),'Identidades documentales')
    check(len({r['sha256_pdf'] for r in rec.values()})==322, 'PDF repetidos')
    check(len(set(r['archivo'] for r in manifest.values()))==322, 'Rutas repetidas')
    pcount=0
    with zipfile.ZipFile(BASE/'datos/textos_oficiales.zip') as z:
        for k,r in manifest.items():
            file = BASE/r['archivo']
            b = file.read_bytes()
            text = (BASE/'fuentes/textos_pdf'/(k+'.txt')).read_bytes()
            check(digest(b)==r['sha256_md'] and gitblob(b)==r['git_blob'] and len(b)==int(r['bytes_md']),r['archivo'])
            check(rec[k]['url']==r['fuente_pdf']==docs[k]['pdf'] and len(r['sha256_pdf'])==64 and rec[k]['sha256_pdf']==r['sha256_pdf'],k+' fuente')
            check(digest(text)==r['sha256_texto']==rec[k]['sha256_txt'] and z.read('fuentes/textos_pdf/'+k+'.txt')==text,k+' texto original')
            md = b.decode()
            check('\n# '+r['titulo']+'\n' in md and r['titulo']==docs[k]['titulo'] and r['fecha_corte']==CUT,k+' título o corte')
            check(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',r['fecha_ultimo_acto'])) and r['fecha_ultimo_acto']<=CUT,k+' fecha de acto')
            check(r['fecha_ultimo_acto'] in md and docs[k]['pdf'] in md and r['sha256_pdf'] in md, k+' cabecera')
            blocks=text.decode().split('\f')
            if not blocks[-1].strip(): blocks.pop()
            check(plain(r["titulo"]).replace(" ","") in plain(blocks[0]).replace(" ",""), k+" título en portada PDF")
            page_sha=[digest(''.join(t.split()).encode()) for t in blocks]
            verify_pages(md,page_sha)
            check(len(page_sha)==int(r['paginas_verificadas'])==int(rec[k]['paginas_pdf'])==int(rec[k]['paginas_con_texto']),k+' páginas')
            pcount+=len(page_sha)
    check(manifest['061']['fecha_ultimo_acto']=='2026-11-13' and manifest['315']['fecha_ultimo_acto']=='2026-11-27','Ejercicios 2027')
    check(all(manifest[k]['efecto_transitorio']=='2027-01-01' for k in ('061','061A','315','315A')),'Fecha de transición presupuestaria')
    selected={k for k,r in nod.items() if r['estado_catalogo'] in ('seleccionado','transición gradual')}
    check(len(selected)==315, 'Universo principal')
    men=readtable(out/'menciones.csv')
    byart=defaultdict(list)
    for m in men:byart[m['id_articulo']].append(m)
    seen=set(); labels=defaultdict(set); counts=Counter(); pages=0
    with (out/'articulado.jsonl').open() as f:
        for ln in f:
            a=json.loads(ln); k=a['ley']; aid=a['id']
            check(aid not in seen and a['clave'] not in labels[k] and a['ocurrencia']==1,aid)
            seen.add(aid); labels[k].add(a['clave']); counts[k]+=1
            if aid in byart:
                text,_,coords=get_text(a); coords=set(coords)
                for e in byart[aid]:
                    check(text[int(e['desde_articulo']):int(e['hasta_articulo'])]==e['expresion'],aid+' expresión')
                    check((int(e['linea']),int(e['pagina'])) in coords,aid+' coordenadas')
                    pages+=1
    check(pages==len(men) and set(byart)<=seen,'Evidencias sin origen')
    check(all(int(r['articulos'])==len(labels[k])==counts[k] and r['fin_articulado'] for k,r in nod.items()),'Articulado')
    for k in CDPD:
        integers={int(s) for s in labels[k] if s.isdigit()}
        check(integers==set(range(1,max(integers)+1)),k+' hueco numérico')
    full=Counter((r['id_articulo'],r['ley_destino']) for r in men if r['decision']=='aceptada')
    measured={(r['id_articulo'],r['ley_destino']):int(r['menciones']) for r in readtable(out/'incidencias.csv')}
    check(dict(full)==measured,'Conciliación de menciones con incidencias')
    chosen={e:w for e,w in measured.items() if e[0].split('::')[0] in selected and e[1] in selected}
    sec=readtable(out/'sectores.csv')
    check(len(sec)==12 and sum(int(x['incidencias_emitidas']) for x in sec)==len(chosen)==sum(int(x['incidencias_recibidas']) for x in sec),'Conciliación sectorial')
    check(sum(int(x['incidencias']) for x in readtable(out/'flujos_entre_sectores.csv'))==len(chosen),'Matriz sectorial')
    ns={'g':'http://graphml.graphdrawing.org/xmlns'}
    def graph(path):
        root=ET.parse(path)
        pairs={}
        for e in root.findall('.//g:edge',ns):
            pair=(e.attrib['source'][1:],e.attrib['target'][1:])
            check(pair not in pairs, 'Arista repetida en GraphML')
            pairs[pair]=int(e.find('g:data',ns).text)
        return pairs
    check(graph(out/'redes/global.graphml')==chosen,'GraphML global')
    parts={}
    for r in readtable(out/'redes/indice.csv'):
        d=graph(out/'redes'/r['archivo'])
        check(len(d)==int(r['incidencias']) and not(parts.keys() & d.keys()),r['archivo'])
        parts.update(d)
    check(parts==chosen,'GraphML por sector')
    pairs=readtable(out/'21_pares_CDPD.csv'); ctrl=readtable(out/'control_42_direcciones_CDPD.csv')
    check(len(ctrl)==42 and all(x['coincide_frecuencia']=='1' and x['coincide_presencia']=='1' for x in ctrl),'Contraste independiente de la cohorte')
    check(len(pairs)==21 and sum(int(r['presencia']) for r in pairs)==7,'21 pares')
    unresolved=[x for x in readtable(out/'anclas_articulo_destino.csv') if x['destino_detectado']=='0']
    writecsv(aud/'anclas_sin_articulo_destino.csv',unresolved, list(readtable(out/'anclas_articulo_destino.csv')[0]))
    rng=random.Random(20261215); muestra=[]
    accepted=[m for m in men if m['decision']=='aceptada' and {m['ley_origen'],m['ley_destino']}<=selected]
    for s in sorted({r['sector'] for r in nod.values()}):
        e=rng.choice([m for m in accepted if nod[m['ley_origen']]['sector']==s])
        muestra.append(dict(sector=s,id_articulo=e['id_articulo'],ley_destino=e['ley_destino'],titulo_destino=nod[e['ley_destino']]['titulo'],
                            pagina=e['pagina'],fuente=manifest[e['ley_origen']]['fuente_pdf']+'#page='+e['pagina'],pasaje=e['pasaje']))
    writecsv(aud/'muestra_12_sectores.csv',muestra)
    data=dict(corte=CUT,documentos=len(manifest),pdf_con_huellas_distintas=len(rec),titulos_cotejados_en_portada=len(manifest),paginas_textuales_verificadas=pcount,
              ordenamientos_principales=len(selected),articulos_documentales=len(seen),articulos_principales=sum(counts[k] for k in selected),
              articulos_con_identificador_repetido=0,evidencias_con_coordenadas_verificadas=pages,
              incidencias_principales=len(chosen),menciones_principales=sum(chosen.values()),sectores=len(sec),archivos_graphml_verificados=13,
              pares_CDPD_con_mencion=7,pares_que_se_compararon=21,direcciones_con_conteo_verificado_independientemente=len(ctrl),
              pasajes_CDPD=sum(int(e['menciones_extractor']) for e in ctrl),
              anclas_con_numero_destino_sin_rotulo=len(unresolved),sha256_textos_congelados=digest((BASE/'datos/textos_oficiales.zip').read_bytes()))
    (aud/'control_integridad.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(data,ensure_ascii=False))


if __name__=='__main__':
    main()
