# legaldata-mx

Bóveda documental de legislación federal mexicana y mediciones reproducibles de sus remisiones. Forma parte del trabajo de **NormTrace** sobre relaciones normativas e institucionales, incluido el análisis de derechos de las personas con discapacidad.

## Corte documental: 15 de diciembre de 2026

La actualización coteja el catálogo aportado y el catálogo oficial de la [Cámara de Diputados](https://www.diputados.gob.mx/LeyesBiblio/index.htm), conserva la procedencia de cada documento y distingue publicación, reforma, sentencia, actualización de cantidades, abrogación y entrada en vigor anunciada.

| Control | Resultado |
|---|---:|
| Entradas identificadas en el catálogo | 322 |
| Markdown en la bóveda normalizada | 322 |
| PDF oficiales descargados y convertidos | 19 |
| Páginas de esos PDF | 3,917 |
| Markdown históricos conservados para la reconstrucción v04 | 319 |
| Contenidos distintos en esa copia histórica | 317 |
| Instrumentos ausentes incorporados | 5 |
| Contenidos con incidencias de título, tipo o metadatos corregidas | 46 |
| Falsos encabezados de artículo demovidos | 4 |

Los 19 documentos adquiridos no representan 19 reformas: incluyen leyes nuevas, ejercicios presupuestarios futuros, avisos de abrogación y la sustitución del Código Militar de Procedimientos Penales, cuyo archivo anterior contenía el cuerpo de otro código.

El catálogo contiene instrumentos históricos y futuros. La clasificación documental distingue **314 instrumentos seleccionables según las etiquetas del catálogo, 5 históricos, 2 futuros y 1 con transición progresiva**. Ninguna de esas etiquetas certifica la vigencia material de todas sus disposiciones. En particular, el PDF de la Ley Federal de Cinematografía todavía declara «TEXTO VIGENTE», mientras el catálogo informa su abrogación: ambas evidencias y la discrepancia permanecen registradas.

## Organización

| Carpeta | Contenido |
|---|---|
| `boveda/` | Markdown normalizados; una identidad documental por archivo. |
| `fuentes/` | Fuentes oficiales, URLs y huellas para comprobar su procedencia. |
| `catalogo/` | Conciliación, decisiones de actualización y correspondencia de nombres. |
| `historico/` | Insumos históricos conservados para reproducir y comparar. |
| `scripts/` | Conversión, inventario y herramientas reproducibles. |
| `mediciones/` | Código recuperado, ejecuciones y resultados vinculados a su corpus. |
| `auditoria/` | Comprobaciones de integridad y registro de modificaciones. |
| `docs/` | Alcance, conservación de versiones y criterios de actualización. |

Los títulos históricos truncados se conservan como evidencia. No se convierten automáticamente en equivalencias jurídicas. Las dos leyes de Amnistía se distinguen por instrumento y fecha.

## Reproducibilidad

Cada Markdown conserva su identificador, fuente, fechas diferenciadas, huella y decisiones de normalización. Los PDF convertidos mantienen marcadores de página. Las tablas se conservan como texto de disposición fija; la comprobación de caracteres no equivale a una validación visual exhaustiva ni semántica.

La medición anterior se recuperó de `legal_analysis_vault`: su receta `PIPELINE_v2.md` usa el corpus **v03**, no la copia **v04**. Sus resultados y los de la actualización se mantienen separados. El extractor histórico y cualquier adaptación de lectura tienen identidades distintas: una diferencia de formato no se interpreta como una reforma legal.

Las cifras de extracción representan observaciones producidas por reglas explícitas. Una referencia sin resolver no demuestra por sí sola una abrogación; una arista no demuestra cooperación efectiva, cumplimiento ni acoplamiento institucional observado.

## Versiones para investigación y seguimiento

Una publicación científica puede citar un corte estable del corpus, el código, las clasificaciones, los parámetros y los resultados. Las detecciones posteriores del DOF o de Diputados alimentan otro corte, conservando la versión citada. El criterio está desarrollado en [Cortes y actualizaciones](docs/CORTES_Y_ACTUALIZACIONES.md).

La fecha de descarga y la fecha jurídica de un cambio son campos diferentes. El presupuesto publicado para 2027 se conserva como documento publicado con efectos futuros, sin mezclarlo automáticamente con el corte de aplicabilidad de 2026.

## Autoría y fuentes

Proyecto de Adela Santos. Textos normativos y metadatos documentales procedentes de fuentes oficiales identificadas en cada registro. El repositorio conserva la evidencia necesaria para revisar las decisiones de procesamiento; los materiales personales, entornos virtuales y credenciales de la carpeta de trabajo no forman parte del corpus publicado.
