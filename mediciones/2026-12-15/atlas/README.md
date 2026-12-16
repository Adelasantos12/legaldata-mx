# Atlas de remisiones de la legislación federal mexicana

**Corte del 15 de diciembre de 2026.** El mapa reúne 315 ordenamientos de doce macromaterias. Permite recorrer la red federal completa, cambiar de sector y abrir el conjunto transversal de siete leyes de discapacidad. El archivo HTML incluye los datos y funciona localmente en un navegador reciente. [Descargar red_federal.html](https://raw.githubusercontent.com/Adelasantos12/legaldata-mx/main/mediciones/2026-12-15/atlas/red_federal.html).

[atlas_remisiones_2026-12-15.pdf](atlas_remisiones_2026-12-15.pdf) contiene catorce láminas vectoriales, una federal, una de discapacidad y una por cada sector de origen.

## Actores, responsabilidades y Gephi

El atlas incluye una [red de actores y responsabilidades en discapacidad](https://adelasantos12.github.io/legaldata-mx/actores/), con 28 disposiciones de acción, 27 actores o categorías y 45 participaciones. Los pasajes se vinculan con el artículo congelado y su página. Los pesos verbales, modales y de rol se contrastan en ocho escenarios. La segunda vista identifica las menciones nominales de 22 dependencias en el conjunto de 315 ordenamientos. [Método, algoritmo y controles](actores/README.md).

La vista de remisiones abre en círculo por sector. Se puede recuperar la geometría previa con «Por conexiones o por modo». La página exporta la selección a GEXF. Los grafos completos incluyen posiciones, colores y atributos compatibles con [Gephi de escritorio y Gephi Lite](gephi/).

## Cómo leer una conexión

Una flecha sale de la ley citante y llega a la ley citada. El color representa la materia asignada a cada ordenamiento. En la representación de leyes, el grosor indica cuántos artículos distintos de la ley de origen citan a la ley de destino. La posición en pantalla facilita la lectura. La vista de dos modos representa los artículos mediante rombos y los ordenamientos citados mediante círculos. El diseño circular usa dos anillos para distinguir los modos. La opción por conexiones o por modo recupera la disposición previa en dos bandas.

El panel permite buscar una ley por título, identificador o sigla del archivo. Al seleccionar una ley se pueden consultar sus remisiones salientes y entrantes. Al seleccionar una dirección aparecen todos los artículos que la sustentan, el número de menciones, la primera página de cada artículo que contiene la cita y el Markdown congelado. La vista de discapacidad también muestra los pasajes de sus 42 menciones. En el mapa federal se pueden ordenar las leyes por número de leyes citantes o por intermediación entre sectores.

## Unidades y alcance

Se tomó como unidad de observación la mención nominal a otro ordenamiento dentro del articulado ordinario. La matriz binaria de incidencia tiene una fila por artículo citante y una columna por ordenamiento citado. Varias menciones del mismo artículo al mismo ordenamiento suman una incidencia. El mapa dirigido de leyes resulta de agrupar los artículos por su ley de origen. Una flecha exige una referencia en el sentido indicado. La proximidad temática por sí sola no genera una flecha. Este diseño conserva el nivel de dos modos para medir y devuelve la identidad del artículo de origen al explorar el mapa de leyes. [Knoke, Diani, Hollway y Christopoulos, *Multimodal Political Networks* (2021)](https://doi.org/10.1017/9781108985000).

Se usaron las doce macromaterias del proyecto. Cada instrumento tiene una adscripción principal y cada artículo hereda la de su ley. Siete adscripciones se asignaron para este corte. Los colores permiten reconocer esa clasificación previa. La selección principal incluye 314 instrumentos clasificados para el corte y el Código Federal de Procedimientos Civiles en transición gradual. El universo documental también conserva cinco históricos y dos correspondientes al ejercicio de 2027. Los transitorios y los anexos permanecen en la bóveda. La red mide menciones expresas según el diccionario depositado. Una evaluación de jerarquía, obligatoriedad, coordinación institucional o aplicación efectiva requiere el examen del contenido y de las disposiciones transitorias. [Bóveda congelada](https://github.com/Adelasantos12/legaldata-mx/tree/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15).

| Medida | Resultado | Universo |
|---|---:|---|
| Artículos ordinarios | 43,389 | 315 instrumentos de la selección |
| Artículos citantes y ordenamientos citados | 4,191 y 235 | Nodos activos de los dos modos |
| Vínculos artículo → ley | 5,626 | Incidencias externas distintas |
| Menciones | 6,826 | Repeticiones incluidas |
| Vínculos entre sectores | 3,236 (57.52 %) | De las 5,626 incidencias |
| Conexiones ley → ley | 2,405 | Pares ordenados de leyes distintas |
| Densidad de la red de leyes | 2.43 % | 2,405 / (315 × 314) |
| Componente débil principal y leyes aisladas | 302 y 13 | Conectividad al omitir el sentido de las flechas |

## Leyes citadas y leyes que intermedian

La Constitución recibió remisiones de **202 leyes distintas**, documentadas en **850 artículos citantes**. La Ley Federal de Procedimiento Administrativo recibió remisiones de 99 leyes. La frecuencia de ser citada y la posición dentro de trayectorias que conectan otras leyes responden a preguntas diferentes.

La intermediación se calculó sobre las 2,405 conexiones dirigidas. Cada paso entre leyes tiene longitud uno. Si hay varios caminos mínimos para el mismo par de extremos, la contribución de un camino que pasa por una ley se pondera por la fracción de caminos que atraviesan esa ley. Se excluyen como extremos la propia ley intermediaria. Los pares sin camino contribuyen cero. El indicador intersectorial considera únicamente pares ordenados de extremos que pertenecen a sectores distintos y divide por el total de esos pares posibles para cada intermediario. Se verificó la suma de las contribuciones con las distancias de todos los pares alcanzables.

| Posición | Intermediación entre sectores | Valor normalizado |
|---:|---|---:|
| 1 | Código Penal Federal | 9.09 % |
| 2 | Ley del Impuesto sobre la Renta | 8.19 % |
| 3 | Constitución Política de los Estados Unidos Mexicanos | 7.91 % |
| 4 | Código Fiscal de la Federación | 7.88 % |
| 5 | Ley Orgánica de la Administración Pública Federal | 6.43 % |

Estas cifras describen trayectorias en el sistema de citas observado. La tabla por ley conserva también la intermediación en todos los pares de la red federal. [medidas_por_ley.csv](medidas_por_ley.csv) · [remisiones_ley_a_ley.csv](remisiones_ley_a_ley.csv).

## Medición bimodal y sectorial

La densidad rectangular entre los nodos activos es 0.005712, con denominador 4,191 × 235. El denominador incluye las celdas de artículo y ley propia aunque la extracción excluya las autorreferencias. Se contaron **5,384 ciclos de cuatro**. Cada ciclo corresponde a dos artículos distintos que citan las mismas dos leyes. Cada combinación se contó una vez. La equivalencia calculada por *netrics* fue 0.03175 en la red principal.

Para estudiar coincidencia sectorial se usó la subred de 835 artículos que citan al menos dos leyes, 207 leyes citadas y 2,270 incidencias. La modularidad bipartita de Barber para la partición sectorial fijada de antemano fue **0.26345**. Se contrastó con 2,000 permutaciones de etiquetas entre leyes que conservan la adscripción de sus artículos a su ley de origen. El valor p unilateral fue 0.00050. La regresión lineal de la incidencia sobre coincidencia de sector, con controles por logaritmo de uno más el grado de cada modo, arrojó un coeficiente de 0.02833. En 1,000 permutaciones independientes de filas y columnas el valor p bilateral fue 0.000999. Esta segunda permutación permite que los artículos de una misma ley se separen y puede ocupar celdas de ley propia. Los resultados dependen de la codificación, del recorte y del modelo nulo. [Barber (2007)](https://doi.org/10.1103/PhysRevE.76.066102) · [medidas.json](medidas.json).

Como contraste adicional se generaron 999 redes bipartitas. Cada artículo conservó su número de destinos distintos y eligió sin reemplazo entre los 207 destinos posibles, excluida su propia ley. Los grados de entrada de las leyes variaron. El promedio simulado fue **208.08 ciclos de cuatro** y el intervalo observado en las réplicas, de 161 a 256. El valor p superior de Monte Carlo fue 0.001, con corrección de una unidad en numerador y denominador. El contraste cuantifica la diferencia respecto de ese modelo uniforme. Una parte de la diferencia puede proceder de la concentración de citas en unas pocas leyes. Se depositan la semilla y el código.

En la vista sectorial se pueden consultar remisiones emitidas, recibidas o internas. Las medidas bimodales sectoriales del CSV agrupan por sector de la **ley de origen** y admiten destinos de cualquier sector de la selección. Las sumas de vínculos emitidos y recibidos dan por separado 5,626. Los ciclos calculados dentro de cada partición de artículos omiten los ciclos cuyos dos artículos citantes pertenecen a sectores distintos. [medidas_por_sector.csv](medidas_por_sector.csv) · [matriz_12x12.csv](../matriz_12x12.csv).

## Discapacidad

En la cohorte de Vivienda, Seguro Social, Trabajo, Educación, Movilidad y Seguridad Vial, Salud e Inclusión de las Personas con Discapacidad, **7 de los 21 pares** tuvieron alguna remisión nominal. Se observaron **11 direcciones, 42 menciones y 35 incidencias en 34 artículos distintos**. La reevaluación de las fuentes históricas de junio dio las mismas frecuencias para las 42 direcciones posibles. Una dirección con evidencia es Trabajo → Salud en el artículo 353-A, fracción II, de la Ley Federal del Trabajo. La Ley de Vivienda queda aislada dentro de la cohorte y cita a 12 ordenamientos en el universo federal. La pertenencia a la cohorte se codificó a nivel de ley. El contenido de cada pasaje permite establecer cuál de las remisiones se refiere expresamente a discapacidad. [pares_discapacidad.csv](../pares_discapacidad.csv) · [pasajes_discapacidad.csv](../pasajes_discapacidad.csv).

## Revisión de nueve localizadores

Se revisaron las nueve filas en las que el extractor reconoció un número citado y carecía de un artículo de destino coincidente en el ordenamiento del corte. Siete son localizadores externos distribuidos en cuatro menciones nominales. Dos son internos. El registro conserva instrumento, artículo, página y fuentes para cada decisión. [nueve_localizadores.csv](nueve_localizadores.csv).

| Origen | Número citado | Resultado del cotejo |
|---|---|---|
| Instituciones de Crédito, art. 187 | 28 Bis de Agrupaciones Financieras | Se localizó en la ley de 1990, sustituida por la ley expedida en 2014. [Texto histórico, p. 18](https://www.diputados.gob.mx/LeyesBiblio/abro/lraf/LRAF_abro.pdf#page=18) |
| Instituciones de Crédito, art. 194 | 31 bis de Competencia Económica | La disposición sobre clasificación de la información figura en la ley anterior de 1992. [Texto histórico, p. 21](https://www.diputados.gob.mx/LeyesBiblio/abro/lfce/LFCE_abro.pdf#page=21) |
| Comisión Nacional Bancaria y de Valores, art. 15, y Sistemas de Ahorro para el Retiro, art. 68 | 16 bis 7 en el primero, y 16 bis 2, 3, 7 y 8 en el segundo | Los numerales pertenecen a la Ley del Mercado de Valores de 1975. El texto histórico registra la reforma de los numerales 2 y 3 y la derogación de los numerales 7 y 8 en 2001. [Orden Jurídico Nacional](https://www.ordenjuridico.gob.mx/Publicaciones/pdf/L79.pdf#page=17) |
| Comunicación Social, art. 26 | 5 Bis de la propia ley | El último párrafo publicado el 2 de junio de 2023 conserva la remisión. El artículo de destino aparece suprimido por los efectos de la acción de inconstitucionalidad 29/2023 y acumuladas. La nota de las pp. 13–14 explica el texto que se incorporó después de la declaratoria. [Decreto](https://www.diputados.gob.mx/LeyesBiblio/ref/lgcs/LGCS_ref03_02jun23.pdf#page=1) · [Compilación, p. 13](https://www.diputados.gob.mx/LeyesBiblio/pdf/LGCS.pdf#page=13) |
| Derechos de Niñas, Niños y Adolescentes, art. 135 Ter | 157 de la propia ley | El número figura en el decreto de adición de 2023. El articulado ordinario del corte termina en el 154. El destino queda sin identificar. [Decreto, p. 2](https://www.diputados.gob.mx/LeyesBiblio/ref/lgdnna/LGDNNA_ref13_08may23.pdf#page=2) · [Compilación, p. 70](https://www.diputados.gob.mx/LeyesBiblio/pdf/LGDNNA.pdf#page=70) |

Como prueba de sensibilidad se retiraron exclusivamente las cuatro menciones externas que nombran preceptos históricos. El número de menciones pasa de 6,826 a 6,822 y las incidencias, de 5,626 a 5,623. El artículo 194 de Instituciones de Crédito contiene otras dos menciones a Competencia Económica y conserva esa incidencia. Las **2,405 direcciones ley → ley** persisten gracias a otros artículos o menciones. Entre sectores quedan 3,235 incidencias, frente a 3,236 en la red nominal. En discapacidad se mantienen los siete pares y las 42 menciones. La sensibilidad verifica el efecto de esas cuatro ocurrencias sobre el conteo. La correspondencia jurídica con artículos sucesores requeriría un análisis de disposiciones transitorias caso por caso. [sensibilidad_versiones.csv](sensibilidad_versiones.csv).

## Reproducción

En una copia del repositorio, ejecutar primero la [medición de base](../REPRODUCIR.md) desde la raíz, incluidas las medidas de Python y R. El atlas usa Python, NumPy, SciPy y NetworkX 3.6.1. Para las láminas vectoriales se usó ReportLab 4.4.9. El HTML ya contiene una copia de los datos y sirve de plantilla para regenerarlos. Para conservar los originales se puede indicar otra carpeta con `--salida`.

```sh
python3 mediciones/2026-12-15/atlas/construir_atlas.py .
python3 mediciones/2026-12-15/atlas/revisar_anclas.py .
python3 mediciones/2026-12-15/atlas/figuras_pdf.py
```

Los dos primeros scripts también aceptan como argumento el ZIP público de la medición en lugar de la carpeta raíz.

Una nueva ejecución desde los 322 Markdown verificó 43,648 artículos ordinarios en la colección de 322 instrumentos. La salida coincidió con la obtenida a partir del texto paginado de los PDF en identificadores, cuerpos de artículo normalizados, ocurrencias, decisiones y páginas. Los 13 GraphML, las dos salidas de modelos bimodales y el archivo de equivalencia de cuatro ciclos coincidieron byte por byte. Los números de línea de las dos serializaciones pueden variar. El corte usa como referencia documental el 15 de diciembre y la revisión de los localizadores se realizó el 16 de diciembre de 2026.

