# Remisiones entre ordenamientos federales de México

**Corte documental del 15 de diciembre de 2026.** La bóveda contiene 322 instrumentos y 19,402 páginas. Cotejamos los títulos con las portadas oficiales y reconstruimos las páginas a partir del Markdown. Todos los caracteres extraídos del PDF se conservan en el mismo orden al normalizar espacios. Los transitorios, anexos y decretos de reforma que figuran en los textos oficiales pueden consultarse en los Markdown. Para imágenes y tablas de composición compleja, cada archivo enlaza el PDF. [Bóveda congelada](https://github.com/Adelasantos12/legaldata-mx/tree/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15) · [Manifiesto de fuentes y huellas](https://github.com/Adelasantos12/legaldata-mx/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/datos/manifiesto_markdown.csv).

## Las siete leyes de discapacidad

**Siete de 21 pares de leyes tienen al menos una remisión nominal en alguna dirección.** Se encontraron 42 menciones en 11 direcciones. Corresponden a 35 vínculos artículo–ordenamiento y a 34 artículos citantes distintos. Una búsqueda independiente en los cuerpos de las siete leyes confirmó la presencia o ausencia y la frecuencia en las 42 direcciones posibles. La copia histórica de junio, leída con las cabeceras corregidas, arrojó las mismas frecuencias en las 42 direcciones.

| Primera ley | Segunda ley | Menciones de la primera a la segunda | Menciones de la segunda a la primera |
|---|---|---:|---:|
| Seguro Social | Trabajo | 22 | 10 |
| Trabajo | Educación | 1 | 1 |
| Trabajo | Salud | 1 | 1 |
| Trabajo | Inclusión | 0 | 1 |
| Educación | Salud | 2 | 0 |
| Educación | Inclusión | 1 | 1 |
| Movilidad y Seguridad Vial | Inclusión | 1 | 0 |

La lectura directa de los Markdown de junio con el extractor histórico había omitido las cabeceras de Trabajo y Vivienda, y había arrojado seis pares. El artículo 353-A, fracción II, de la Ley Federal del Trabajo menciona a la Ley General de Salud al definir la unidad médica receptora de residentes. En sentido inverso, el artículo 127 de la Ley General de Salud cita a Trabajo respecto de labores peligrosas e insalubres. Se conservó la letra de 353-A para identificar el precepto con precisión. [Trabajo, página 105](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf#page=105) · [Salud, página 76](https://www.diputados.gob.mx/LeyesBiblio/pdf/LGS.pdf#page=76).

Vivienda carece de menciones directas con las otras seis leyes del grupo. En la red federal principal, sus artículos sí remiten a 12 ordenamientos distintos. El indicador de la cohorte mide referencias entre leyes seleccionadas por su relevancia para la discapacidad. La materia de cada pasaje se determina por lectura jurídica. Por ejemplo, el artículo 3, fracción XL, de Movilidad remite a la definición de persona con discapacidad de la ley de inclusión. El artículo 59 de la ley de inclusión cita a Trabajo al regular al personal del Consejo. [Movilidad, página 6](https://www.diputados.gob.mx/LeyesBiblio/pdf/LGMSV.pdf#page=6) · [Inclusión, página 23](https://www.diputados.gob.mx/LeyesBiblio/pdf/LGIPD.pdf#page=23).

## La red federal y sus doce macromaterias

El primer modo de la red contiene artículos citantes y el segundo, ordenamientos citados. Un vínculo une un artículo con una ley que nombra. Si la nombra más de una vez, esas menciones se conservan como peso del vínculo. Los doce grafos sectoriales agrupan las aristas por la macromateria de la ley de origen y conservan todos sus destinos dentro de la selección. Las asignaciones se enlazaron por identidad documental. Siete de las 322 se codificaron para este corte y se identifican en el registro sectorial.

| Medida de la red principal | Resultado |
|---|---:|
| Ordenamientos seleccionados | 315 |
| Artículos ordinarios segmentados | 43,389 |
| Artículos citantes con un destino en la selección | 4,191 |
| Ordenamientos citados | 235 |
| Menciones externas nominales | 6,826 |
| Vínculos artículo–ordenamiento distintos | 5,626 |
| Vínculos dentro de la macromateria de origen | 2,390 |
| Vínculos entre macromaterias | 3,236 (57.5 %) |
| Pares dirigidos distintos de ordenamientos | 2,405 |
| Densidad entre nodos activos | 0.00571 |
| Ciclos de cuatro | 5,384 |

En la subred de artículos que nombran al menos dos destinos distintos hay 835 artículos, 207 ordenamientos citados y 2,270 vínculos. La modularidad bipartita de Barber por macromateria es 0.2634. En la regresión de incidencia con grados de ambos modos, el coeficiente de coincidencia sectorial es 0.02833, con un valor p bilateral de 0.000999 en 1,000 permutaciones. El coeficiente de equivalencia de cuatro ciclos es 0.03175 para la red principal y 0.09214 para la subred. Estos resultados describen la estructura de citas nominales bajo la codificación del proyecto.

## Universo temporal y controles

La colección incluye los 322 instrumentos del catálogo. Para la red principal se seleccionaron 314 clasificados como aplicables según las etiquetas documentales y el Código Federal de Procedimientos Civiles, en transición gradual. Se conservaron en la bóveda cinco instrumentos históricos y dos publicados para el ejercicio 2027. La Ley de Ingresos y el Presupuesto de Egresos de 2026 se incluyeron en la red. Las fechas de publicación, último acto, reforma identificada en portada y efectos expresos figuran por separado. La selección es documental. La vigencia de un artículo concreto depende también de sus disposiciones transitorias. [Catálogo federal](https://www.diputados.gob.mx/LeyesBiblio/index.htm).

| Variante | Instrumentos | Vínculos artículo–ordenamiento |
|---|---:|---:|
| Selección principal | 315 | 5,626 |
| Sin el código en transición gradual | 314 | 5,617 |
| Sin la Constitución | 314 | 4,771 |
| Todo el catálogo, con históricos y futuros | 322 | 5,815 |
| Selección principal con coincidencias sólo por título oficial | 315 | 5,533 |

Se reconocieron títulos oficiales, denominaciones anteriores documentadas y tres formas breves declaradas. La medición usa el articulado ordinario. Las referencias a un reglamento, las autorreferencias y las anáforas sin referente seguro tienen un registro separado. Las denominaciones elípticas, las siglas no codificadas y las remisiones implícitas pueden quedar fuera.

Nueve ocurrencias de la colección completa nombran un número de artículo para el cual no se localizó un rótulo coincidente en el instrumento señalado. La revisión documental posterior identificó siete localizadores externos en leyes anteriores y dos referencias internas. [Revisión de los nueve localizadores y sensibilidad de la medición](atlas/README.md#revisión-de-nueve-localizadores). La referencia al ordenamiento y la identificación del artículo de destino se verificaron por separado. Las filas con un destino de artículo sin confirmar se excluyen al construir vínculos artículo–artículo con destino demostrado.


Una segunda ejecución tomó como único texto de entrada los 322 Markdown del commit. Recuperó los mismos 43,648 cuerpos de artículo de la colección tras normalizar espacios. Las dos ejecuciones coincidieron en ocurrencias, páginas, decisiones y vínculos. El GraphML global y los doce sectoriales son idénticos byte por byte. [Instrucciones de réplica](REPRODUCIR.md).

## Archivos

- [Matriz de los 21 pares de discapacidad](pares_discapacidad.csv) y [42 pasajes con enlace a la página oficial](pasajes_discapacidad.csv).
- [Resultados por macromateria](sectores.csv) y [matriz de flujos entre sectores](matriz_12x12.csv).
- [Red global, doce redes sectoriales, incidencias, registros de evidencia y controles de réplica](remisiones_federales_2026-12-15.zip). Los GraphML pueden abrirse en Gephi o Cytoscape.


## Mapa interactivo

El atlas permite explorar las 315 leyes e instrumentos, las doce macromaterias y el recorte de discapacidad. Cada dirección se abre en sus artículos y páginas de origen. [Abrir la guía y descargar el mapa](atlas/README.md).

