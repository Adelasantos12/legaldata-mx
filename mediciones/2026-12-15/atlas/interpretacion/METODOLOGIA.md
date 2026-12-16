# Cómo se construyó y midió la red

**NormTrace · legislación federal mexicana · 15 de diciembre de 2026.** Se publican el corpus, las reglas de extracción, las decisiones de codificación y las salidas numéricas. Cada medida conserva su unidad de observación. El índice verbal es una convención operativa de NormTrace. La literatura fundamenta la separación entre acción, modalidad y papel, y las pruebas de sensibilidad permiten evaluar qué resultados cambian al modificar los coeficientes.

[Lectura teórica](README.md) · [Código del extractor de remisiones](../../../../codigo/medir.py) · [Código del algoritmo verbal](../actores/algoritmo_verbos.py) · [Medición de actores](../actores/medir_actores.py) · [Código del contraste de ciclos](contraste_ciclos.py)

## Corpus y reglas de inclusión

La bóveda congelada reúne 322 instrumentos en Markdown. La selección principal contiene 314 clasificados para el análisis y el Código Federal de Procedimientos Civiles en transición. Cinco instrumentos históricos y dos correspondientes a 2027 se mantienen en el acervo documental. Se separan las fechas de publicación, reforma y efectos. La extracción trabaja sobre artículos ordinarios y conserva el texto y la página oficial para verificación. Una regla de vigencia concreta puede depender del transitorio y del ámbito territorial. Al reproducir el corte con los Markdown y con la extracción paginada de los PDF se recuperaron los mismos 13 grafos. [Bóveda](../../../../boveda/2026-12-15) · [Manifiesto y huellas](../../../../datos/manifiesto_markdown.csv) · [Instrucciones de reproducción desde Markdown o PDF](../../REPRODUCIR.md)

## Red de remisiones

**Unidad.** Una fila representa un artículo citante, identificado por ley y artículo. Una columna representa un ordenamiento de destino. La referencia reconocida por nombre o variante del diccionario genera una incidencia binaria por par. Se cuenta aparte cuántas veces se nombra ese destino. Se excluyen autorreferencias de ley. Las anáforas, siglas no resueltas y vínculos implícitos limitan la cobertura. En la agregación dirigida ley–ley, el peso cuenta artículos distintos que citan ese destino. [Extracción](../../../../codigo/medir.py) · [Segmentación](../../../../codigo/segmentar.py) · [Construcción del atlas](../construir_atlas.py)

**Comparación sectorial.** Cada artículo hereda la materia de su ordenamiento. Los doce grafos parten de artículos de cada materia y admiten destinos de cualquier sector. Cada incidencia ocupa exactamente una celda de la matriz dirigida de 12 × 12. Para una fila se divide cada celda entre todas las incidencias emitidas por ese sector. La proporción interna de referencia bajo independencia se obtiene sumando, para cada sector, el producto de su proporción de salidas por su proporción de entradas. La referencia es descriptiva. Los sectores se definieron de antemano. [Tabla de sectores](../../sectores.csv) · [Matriz intersectorial](../../matriz_12x12.csv) · [Cálculo independiente](lecturas_corte.py)

**Cuatro ciclos y comparación por azar.** Un ciclo de cuatro cuenta un par de artículos y un par de leyes citadas por ambos. Si una pareja de destinos aparece en n artículos, aporta n(n−1)/2 ciclos. Un artículo puede contribuir a más de un ciclo. La subred con al menos dos destinos comprende 835 artículos, 207 ordenamientos citados y 2,270 incidencias. Se observaron 5,384 ciclos. En esta subred, 976 incidencias son internas (43.0 %). La proporción marginal esperada es 16.7 %. La modularidad bipartita de Barber de la partición sectorial previamente fijada es 0.26345. En 2,000 permutaciones de etiquetas por ley, manteniendo juntos sus artículos, el valor p unilateral fue 1/2,001. [Medición original](../medidas.json) · [Barber (2007)](https://doi.org/10.1103/PhysRevE.76.066102)

El contraste adicional intercambia los destinos de dos vínculos cuando el resultado conserva ambos grados, elimina duplicados y respeta la prohibición de citar la propia ley. Con cuatro semillas y 250 muestras por cadena se obtuvieron 1,000 observaciones. Cada cadena partió de la red observada, con 113,500 intentos iniciales y 11,350 intentos entre muestras. Los rechazos cuentan como pasos. Se verifican los grados, la unicidad y la ausencia de referencias a la propia ley en cada muestra. El promedio fue 2,925.84 y el intervalo central empírico del 95 % fue de 2,540.775 a 3,325.125. Se trata de cuantiles de simulación. El procedimiento no establece independencia entre muestras ni calcula una probabilidad exacta. No fija los sectores ni la dependencia entre artículos de un mismo ordenamiento. [Algoritmo](contraste_ciclos.py) · [Semillas y resumen](resultados/resumen_contraste.json) · [1,000 observaciones](resultados/permutaciones_ambos_grados.csv)

## Algoritmo de verbos y responsabilidades

La unidad es una actuación con sujeto, predicado rector y ámbito identificables en su párrafo o fracción. La ley de origen y su materia son atributos de la disposición. El algoritmo propone una lectura verbal. La identificación del actor, del papel que desempeña y de la unidad de acción se adjudica con el pasaje y su encabezado. [Diccionario y código](../actores/algoritmo_verbos.py) · [Codificación trazable](../actores/codificacion.json) · [Basurto et al. (2010)](https://doi.org/10.1177/1065912909334430) · [Gramática institucional 2.0](https://doi.org/10.1111/padm.12719)

1. Se segmenta la disposición y se conserva el encabezado que gobierna una fracción. Se distingue el predicado rector de la finalidad y las subordinadas.
2. Se reconocen lemas y formas flexionadas del diccionario. Se revisa la modalidad del enunciado. Las excepciones o negaciones de alcance ambiguo y la ausencia de un predicado identificable producen una abstención para revisión.
3. Una cadena de verbos coordinados con el mismo objeto genera una actuación. La base usa el mayor peso verbal de la cadena. Un escenario alternativo usa el menor. Los predicados con objetos distintos se adjudican por separado.
4. Se resuelven el sujeto y el papel según el texto. Una contraparte de convenio posible queda identificada con peso base cero. Se preservan las denominaciones históricas y se documentan por separado las equivalencias institucionales.
5. Se cotejan artículo, fracción, texto, página y modalidad. El cribado de 511 fragmentos produjo 141 clasificaciones provisionales y 370 abstenciones. Las 28 actuaciones seleccionadas sirvieron para diseñar y comprobar las reglas. Para estimar precisión y cobertura se necesitaría una muestra independiente adjudicada. [Pasajes auditables](../actores/mandatos.csv) · [Cribado completo](../actores/candidatos_para_revision.csv.gz)

**Fórmula.** Para el actor i y la actuación u, Bᵢᵤ vale 1 cuando existe una participación documentada. Su peso es **wᵢᵤ = Bᵢᵤ × vᵤ × dᵤ × rᵢᵤ**. La puntuación del actor es **Sᵢ = ∑ᵤ wᵢᵤ**. Se publican además grado documental, titularidades y escenarios, porque un mismo puntaje puede provenir de combinaciones diferentes de actuaciones y papeles.

| Factor | Ponderación del escenario base | Qué incorpora |
|---|---|---|
| Acción verbal v | 1.00 para actos con producto identificable, como emitir, elaborar u otorgar. 0.75 para coordinar, garantizar o asegurar. 0.50 para promover, impulsar, fomentar o facilitar. | Especificidad prototípica de la actuación. El objeto puede concretar un verbo amplio. |
| Modalidad d | 1.00 para encargo, obligación o prohibición. 0.75 para competencia enumerada. 0.50 para facultad potestativa. | Tipo de formulación jurídica. Se conserva la polaridad de las prohibiciones. |
| Papel r | 1.00 titular. 0.75 organismo por cuyo conducto se ejecuta. 0.50 contraparte de coordinación o elaboración. 0 contraparte potencial. | A quién asigna el texto el predicado y cómo incorpora a los demás participantes. |

**Ejemplo.** En el artículo 10, párrafo primero, de la ley de inclusión, la Secretaría de Salud tiene el encargo de emitir la clasificación nacional de discapacidades en coordinación con el Consejo. Para esta actuación, v = 1 y d = 1. Salud suma 1.00 y el CONADIS 0.50. En el segundo párrafo, la expedición del certificado se atribuye al Sector Salud. En el artículo 1.º constitucional, promover derechos humanos integra una obligación de todas las autoridades en su ámbito de competencia. El 0.50 asignado al lema en el piloto mide una propiedad de la codificación, ajena a la jerarquía o exigibilidad del deber. [Art. 10 y evidencia](https://github.com/Adelasantos12/legaldata-mx/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15/236_LGIPD.md#artículo-10) · [Constitución](https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf)

Las 45 participaciones se desglosan en 35 titulares, siete de coordinación o elaboración, una ejecución por conducto y dos contrapartes posibles. Los ocho escenarios son base, binario, sólo titulares, sin peso verbal, sin peso modal, mínimo verbal, coordinación paritaria y reparto por disposición. La base suma cobertura, especificidad del predicado y papel institucional dentro del piloto. [Tabla de participaciones y escenarios](../actores/participaciones.csv) · [Resultados por actor](../actores/medidas_por_actor.csv) · [Método detallado del piloto](../actores/README.md)

## Controles jurídicos y evidencia sobre derechos

El control de versiones encontró siete localizadores externos de preceptos históricos en cuatro menciones. Al excluir sólo esas menciones, las incidencias bajaron de 5,626 a 5,623 y las 2,405 direcciones ley–ley permanecieron idénticas. El control no sustituye el examen de los transitorios de cada reforma. Los enlaces del piloto pueden cotejarse por fracción. El registro de concordancias documenta, entre otras cosas, la referencia a Bienestar de la antigua denominación Desarrollo Social. [Localizadores y fuentes](../nueve_localizadores.csv) · [Sensibilidad por versión](../sensibilidad_versiones.csv) · [Concordancias jurídicas](resultados/concordancias_juridicas.csv)

La búsqueda del nombre de 22 dependencias federales produjo 891 pares ley–dependencia en 265 instrumentos y 3,122 incidencias artículo–dependencia. Es un índice para localizar pasajes candidatos. Atribuir una responsabilidad exige además examinar predicado, jurisdicción, modalidad y destinatario. Para contrastar aplicación y acceso al derecho hacen falta observaciones externas a la ley. [Menciones por artículo](../actores/menciones_por_articulo.csv.gz) · [Lectura de gobernanza y derechos](README.md)

## Reproducir los resultados

Desde la raíz del repositorio, con Python 3.10 o posterior, se pueden reconstruir los resúmenes y las 1,000 simulaciones en un directorio nuevo o propio. Se utiliza la biblioteca estándar de Python.

~~~sh
atlas=mediciones/2026-12-15/atlas
salida=$(mktemp -d)
python3 "$atlas/interpretacion/lecturas_corte.py" "$atlas" --salida "$salida/lecturas.json"
python3 "$atlas/interpretacion/contraste_ciclos.py" "$atlas/gephi/articulos-federales.gexf" --salida "$salida"
~~~

El archivo de resumen registra la versión del intérprete. Para repetir exactamente la secuencia archivada se utilizó Python 3.14.4. La generación de la bóveda y las mediciones originales tiene sus propias instrucciones, incluidos los cotejos PDF–Markdown y las rutinas de R. El ZIP de réplica también conserva las entradas y scripts de la corrida original. [Extracción y medición desde la bóveda](../../REPRODUCIR.md) · [Actores, ponderación y verificador](../actores/README.md) · [Descarga de la réplica](NormTrace_replica_interpretacion_2026-12-15.zip)

