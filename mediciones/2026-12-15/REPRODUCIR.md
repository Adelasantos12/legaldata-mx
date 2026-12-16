# Replicar la medición del 15 de diciembre de 2026

Los comandos se ejecutan desde la raíz de una copia del repositorio. Los archivos Markdown, la tabla de macromaterias, los títulos y los resultados pertenecen al mismo corte.

## Medición directamente desde los Markdown

En una copia nueva y con Python 3.9 o posterior:

```sh
python3 codigo/leer_boveda.py --salida fuentes/textos_pdf
python3 codigo/segmentar.py diciembre
python3 codigo/medir.py diciembre
python3 codigo/resumir.py diciembre
python3 codigo/auditar_cdpd.py
```

La salida queda en `resultados/diciembre`. Se obtienen un GraphML global, doce GraphML por sector, la matriz de flujos y las dos tablas del grupo de discapacidad. El primer comando requiere una carpeta de destino nueva. La página del pasaje se conserva. La posición de línea puede variar al reconstruir el texto desde Markdown.

## Contraste con los PDF

En otra copia limpia del repositorio se pueden recuperar los PDF oficiales. La recuperación comprueba el SHA-256 de cada PDF y de cada texto. Las URL pueden cambiar con reformas posteriores. La extracción original utilizó Poppler 22.12.0, en UTF-8 y modo `-layout`.

```sh
python3 codigo/recuperar_fuentes.py
python3 codigo/segmentar.py diciembre
python3 codigo/medir.py diciembre
python3 codigo/resumir.py diciembre
python3 codigo/auditar_cdpd.py
python3 codigo/verificar.py
python3 codigo/leer_boveda.py --comprobar
```

Para la prueba de permutación se requiere NumPy. Para la medida de equivalencia en R se usaron igraph, manynet y netrics 0.4.0. El análisis usa una matriz binaria con artículos en filas y ordenamientos citados en columnas.

```sh
python3 codigo/bimodal.py
Rscript codigo/cohesion.R
```

## Lectura de los registros

| Archivo del paquete de resultados | Unidad |
|---|---|
| `resultados/diciembre/incidencias_principales.csv` | Un vínculo por artículo citante y ordenamiento citado en la selección de 315 |
| `resultados/diciembre/menciones.csv` | Una detección nominal o un localizador interno expandido, con decisión, pasaje y página |
| `resultados/diciembre/incidencias.csv` | Un vínculo por artículo y ordenamiento en el catálogo de 322 |
| `resultados/diciembre/anclas_articulo_destino.csv` | Un número de artículo citado. La columna `destino_detectado` indica si existe ese rótulo en el texto destino |
| `resultados/diciembre/redes/indice.csv` | Correspondencia de los doce GraphML con la macromateria de origen |
| `auditoria/equivalencia_pdf_markdown.json` | Comparación de ocurrencias, vínculos y 13 GraphML en las dos ejecuciones |
| `auditoria/control_integridad.json` | Páginas, títulos, rótulos, pasajes y controles agregados |
| `auditoria/anclas_sin_articulo_destino.csv` | Listado inicial de nueve localizadores. El dictamen documental de cada uno figura en [nueve_localizadores.csv](atlas/nueve_localizadores.csv) |
| `pasajes_discapacidad.csv` | Las 42 menciones de las siete leyes con título, artículo, página y enlace al PDF |

Un artículo puede citar al mismo ordenamiento con y sin número de artículo de destino. Por eso los conteos de incidencias con y sin localizador pueden solaparse. En la suma de la red principal, cada combinación de artículo y norma de destino cuenta sólo una vez.

## Interpretación y control de recurrencia

[Metodología integrada](atlas/interpretacion/METODOLOGIA.md) · [Dos grados fijos y 1,000 simulaciones](atlas/interpretacion/contraste_ciclos.py) · [Índice de responsabilidad formal y ocho escenarios](atlas/actores/README.md). La lectura del corte, la matriz por materia y sus paquetes de réplica se encuentran en [Interpretación](atlas/interpretacion/README.md).


El [contraste de junio y diciembre](cdpd_comparacion_junio_diciembre.csv) presenta por separado las 42 direcciones posibles de la cohorte. Para repetirlo se necesita el directorio con los siete Markdown de junio que coincidan con las [huellas archivadas](cdpd_fuentes_junio.csv), y la extracción de diciembre en resultados/diciembre. Desde la raíz se ejecuta `python3 codigo/comparar_cdpd.py /ruta/a/los/siete/markdown/de/junio`. [Código de la comparación](../../codigo/comparar_cdpd.py).

Para volver a generar las páginas web de la lectura y la metodología, se usa la CLI de marked 17.0.5 en PATH y `python3 mediciones/2026-12-15/atlas/interpretacion/construir_paginas.py`. La consulta del sitio y los cálculos científicos no requieren marked.
