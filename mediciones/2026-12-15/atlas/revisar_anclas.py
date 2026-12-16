"""Reproduce la sensibilidad a la versión con las nueve incidencias numeradas del corte."""
import argparse
import csv
import gzip
import io
import json
import zipfile
from pathlib import Path
from collections import Counter

HERE=Path(__file__).resolve().parent
DIP="https://www.diputados.gob.mx/LeyesBiblio/"
L79="https://www.ordenjuridico.gob.mx/Publicaciones/pdf/L79.pdf#page=17"
CDPD={"109","126","173","199","206","215","236"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("datos",type=Path,help="Carpeta o ZIP de medición")
    p.add_argument("--salida",type=Path,default=HERE)
    args=p.parse_args()
    pth=args.datos
    z=zipfile.ZipFile(pth) if pth.is_file() else None
    def read(name):
        payload=z.read(name) if z else (pth/name).read_bytes()
        if name.endswith(".gz"):
            payload=gzip.decompress(payload)
        return list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    root="resultados/diciembre/"
    try:
        records=read(root+"menciones.csv")
    except (FileNotFoundError,KeyError):
        records=read(root+"menciones.csv.gz")
    selected={r["id"]:r for r in read(root+"control_segmentacion.csv") if r["estado_catalogo"] in {"seleccionado","transición gradual"}}
    meta={r["id"]:r for r in read("datos/manifiesto_markdown.csv")}
    anchors=[r for r in read(root+"anclas_articulo_destino.csv") if r["destino_detectado"]=="0"]
    assert len(anchors)==9
    historic_lmv=DIP+"ref/lmv/LMV_orig_30dic05.pdf"
    anchors_out=[]
    for r in anchors:
        key=r["clave_destino"];a=r["ley_origen"];b=r["ley_destino"]
        if b=="286" and key=="28-bis":
            status="precepto_en_ley_anterior"
            evidence="Artículo 28 Bis de la ley de 1990, relativo a responsabilidad de la controladora y al dictamen. Abrogación dispuesta en el decreto publicado el 10-01-2014."
            url=DIP+"abro/lraf/LRAF_abro.pdf#page=18"; second="https://dof.gob.mx/avisos/2325/SHCP_100114/SHCP_100114.html"
        elif b=="140" and key=="31-bis":
            status="precepto_en_ley_anterior"
            evidence="Artículo 31 bis de la ley de 1992 sobre clasificación de la información. La expedición de la nueva ley y la abrogación de la anterior constan en el decreto publicado el 23-05-2014."
            url=DIP+"abro/lfce/LFCE_abro.pdf#page=21";second=DIP+"pdf/LFCE.pdf"
        elif b=="122" and key in {"16-bis-2","16-bis-3","16-bis-7","16-bis-8"}:
            status="precepto_en_ley_anterior" if key in {"16-bis-2","16-bis-3"} else "precepto_derogado_en_ley_anterior"
            action="contiene el precepto con texto reformado el 01-06-2001" if status=="precepto_en_ley_anterior" else "registra que el precepto fue derogado el 01-06-2001"
            evidence="La compilación oficial de la ley de 1975 "+action+". La nueva Ley del Mercado de Valores se publicó el 30-12-2005."
            url=L79;second=historic_lmv
        elif a==b=="191" and key=="5-bis":
            status="destino_suprimido_en_la_misma_ley"
            evidence="El artículo 5 Bis fue suprimido tras la acción 29/2023 y acumuladas. El párrafo último del artículo 26 publicado el 02-06-2023 mantiene la remisión. La nota de las pp. 13–14 explica su incorporación posterior a la declaratoria."
            url=DIP+"pdf/LGCS.pdf#page=5";second=DIP+"ref/lgcs/LGCS_ref03_02jun23.pdf#page=1"
        elif a==b=="203" and key=="157":
            status="sin_correspondencia_en_el_corte"
            evidence="La adición publicada el 08-05-2023 menciona expresamente el artículo 157. En el corte, el articulado ordinario termina en el 154. No se asignó un destino alternativo."
            url=DIP+"ref/lgdnna/LGDNNA_ref13_08may23.pdf#page=2";second=DIP+"pdf/LGDNNA.pdf#page=70"
        else:
            raise ValueError((a,b,key))
        anchors_out.append(dict(**r,titulo_origen=meta[a]["titulo"],titulo_destino_nominal=meta[b]["titulo"],clasificacion_revision=status,
            interpretacion_documental=evidence,pdf_origen=meta[a]["fuente_pdf"]+"#page="+r["pagina"],fuente_de_contraste=url,
            segunda_fuente=second,version_md_origen="https://github.com/Adelasantos12/legaldata-mx/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/"+meta[a]["archivo"]))
    args.salida.mkdir(parents=True,exist_ok=True)
    def writefile(name,rows):
        with (args.salida/name).open("w",encoding="utf-8-sig",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)
    writefile("nueve_localizadores.csv",anchors_out)
    key=lambda r:(r["id_articulo"],r["ley_destino"],r["pagina"],r["linea"])
    historical={key(r) for r in anchors if r["tipo"]=="externa"}
    accepted=[r for r in records if r["decision"]=="aceptada" and {r["ley_origen"],r["ley_destino"]}<=selected.keys()]
    assert len(historical)==4 and sum(key(r) in historical for r in accepted)==4
    variants=[]
    for label,data in (("nominal",accepted),("omitir_cuatro_menciones_con_precepto_historico",[r for r in accepted if key(r) not in historical])):
        edges={(r["ley_origen"],r["id_articulo"],r["ley_destino"]) for r in data}
        pairs={(a,b) for a,_,b in edges}
        variants.append(dict(variante=label,articulos_citantes=len({ar for _,ar,_ in edges}),leyes_citadas=len({b for _,_,b in edges}),
                             menciones=len(data),vinculos_articulo_ley=len(edges),vinculos_intersectoriales=sum(selected[a]["sector"]!=selected[b]["sector"] for a,_,b in edges),
                             direcciones_ley_ley=len(pairs),pares_no_dirigidos_cdpd=len({frozenset((a,b)) for a,b in pairs if {a,b}<=CDPD}),
                             menciones_cdpd=sum({r["ley_origen"],r["ley_destino"]}<=CDPD for r in data)))
    assert variants[0]["vinculos_articulo_ley"]-variants[1]["vinculos_articulo_ley"]==3
    writefile("sensibilidad_versiones.csv",variants)
    print(json.dumps(variants,ensure_ascii=False))
if __name__=="__main__":
    main()

