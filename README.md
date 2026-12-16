# legaldata-mx

Bóveda de legislación federal mexicana de NormTrace. El corte del **15 de diciembre de 2026** contiene **322 instrumentos en Markdown**, cotejados con el catálogo de la Cámara de Diputados y el listado de investigación. La nueva extracción abarca los 322 PDF y 19,402 páginas. La revisión respecto de junio identificó 19 instrumentos para incorporación, actualización o corrección.

| Recurso | Acceso |
|---|---|
| Textos completos con cabeceras, articulado, transitorios y anexos textuales | [Bóveda del 15 de diciembre de 2026](boveda/2026-12-15) |
| Fechas, fuentes oficiales, páginas y huellas SHA-256 por documento | [Manifiesto](datos/manifiesto_markdown.csv) |
| Identidades documentales y fichas de la Cámara | [Catálogo](datos/catalogo.csv) |
| Actos e instrumentos identificados al comparar con la bóveda de junio | [Los 19 casos](datos/revision_19_desde_junio.csv) |

Cada archivo conserva el título oficial y una identidad estable. Las dos leyes de Amnistía se distinguen por identificador y fecha. Los membretes y los rótulos originales se conservan en el texto fuente de Markdown. Los comentarios de página permiten localizar un pasaje en el PDF. El cotejo página por página verifica los caracteres textuales en su orden al normalizar espacios. Para el contenido gráfico y la disposición visual de una tabla se conserva el enlace al archivo oficial.

El catálogo reúne 314 instrumentos seleccionados, uno en transición gradual, cinco históricos y dos publicados para el ejercicio 2027. La fecha del último acto y la fecha de efectos se registran por separado. La Ley de Ingresos y el Presupuesto de Egresos de 2026 permanecen en la selección principal. El PDF de la Ley Federal de Cinematografía conserva una leyenda antigua de vigencia y su ficha del catálogo registra la abrogación.

## Atlas, metodología e interpretación

- [Abrir la red federal y las doce redes sectoriales](https://adelasantos12.github.io/legaldata-mx/) · [Explorar actores y responsabilidades](https://adelasantos12.github.io/legaldata-mx/actores/)
- [Leer qué significan los resultados para la gobernanza y los derechos](mediciones/2026-12-15/atlas/interpretacion/README.md) · [Lectura en la web y matriz interactiva](https://adelasantos12.github.io/legaldata-mx/interpretacion/)
- [Método, fórmula de ponderación y reproducción](mediciones/2026-12-15/atlas/interpretacion/METODOLOGIA.md) · [Algoritmo verbal en Python](mediciones/2026-12-15/atlas/actores/algoritmo_verbos.py) · [Extractor de remisiones](codigo/medir.py)
- [Resultados del contraste con grados fijos](mediciones/2026-12-15/atlas/interpretacion/resultados/resumen_contraste.json) · [Informe ilustrado](mediciones/2026-12-15/atlas/interpretacion/NormTrace_interpretacion_red_federal_2026-12-15.pdf)
- [Descargar el atlas portátil con 322 Markdown y seis grafos para Gephi](https://github.com/Adelasantos12/legaldata-mx/archive/refs/heads/atlas-portatil-2026-12-15.zip)

De 5,626 vínculos artículo–ordenamiento, 3,236 cruzan materias. En el piloto de discapacidad, 27 actores o categorías participan en 28 actuaciones codificadas. La lectura teórica sigue una remisión hasta su función jurídica y una atribución hasta su sujeto, modalidad y ámbito de competencia.

El archivo portátil se descarga como un ZIP generado por GitHub a partir de la rama del corte. Incluye los dos visores, la lectura teórica, 322 Markdown, seis grafos GEXF y la réplica de la medición. Tras descomprimirlo, se abre `red_federal.html`.

Cada vínculo de evidencia abre el encabezado del artículo en el lector de la bóveda, con la página del PDF y el Markdown íntegro. Por ejemplo, el [artículo 18 de la ley de inclusión](https://adelasantos12.github.io/legaldata-mx/lectura/236_LGIPD.html#art%C3%ADculo-18) identifica una responsabilidad de las instituciones públicas de vivienda. Para reconstruir los 322 lectores desde la raíz del repositorio se puede ejecutar `python3 mediciones/2026-12-15/atlas/construir_lectores.py --salida lectura`. La comprobación de enlaces de ambos visores se ejecuta con `node mediciones/2026-12-15/atlas/verificar_enlaces.mjs lectura`.

## Medición de las remisiones

[Abrir el atlas interactivo en GitHub Pages](https://adelasantos12.github.io/legaldata-mx/) · [Ver el atlas en PDF](https://adelasantos12.github.io/legaldata-mx/atlas_remisiones_2026-12-15.pdf)

La red principal contiene 5,626 vínculos artículo–ordenamiento. En las siete leyes seleccionadas para el estudio de la discapacidad hay 7 de 21 pares con remisión. El cálculo independiente desde los Markdown y desde los PDF oficiales produjo los mismos 13 grafos. [Informe de resultados](mediciones/2026-12-15/README.md) · [42 pasajes con enlaces a los PDF](mediciones/2026-12-15/pasajes_discapacidad.csv) · [Paquete de redes y auditoría](mediciones/2026-12-15/remisiones_federales_2026-12-15.zip).

Proyecto de Adela Santos. Fuente documental primaria, [Cámara de Diputados del H. Congreso de la Unión](https://www.diputados.gob.mx/LeyesBiblio/index.htm).

[Mapa interactivo de remisiones por sector, evidencia por artículo y medición de discapacidad](mediciones/2026-12-15/atlas/README.md).


