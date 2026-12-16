# Actores y responsabilidades en la legislación federal mexicana

**Corte documental del 15 de diciembre de 2026.** La pregunta del piloto es quién recibe una atribución relativa a la discapacidad, para realizar qué acción y en qué carácter. Cada observación se puede verificar en una disposición de la bóveda congelada. [Explorar el atlas de actores](https://adelasantos12.github.io/legaldata-mx/actores/) · [Explorar las remisiones entre leyes](https://adelasantos12.github.io/legaldata-mx/).

## Tres preguntas y sus unidades de análisis

| Pregunta | Unidad que genera el vínculo | Qué se mide |
|---|---|---|
| ¿Qué ordenamiento cita a otro? | Artículo citante → ley citada | Incidencia binaria por par artículo–destino. En la agregación dirigida por ley de origen, el peso cuenta artículos distintos. |
| ¿En qué instrumentos se nombra a una dependencia? | Ley × dependencia federal | Número de artículos distintos de la ley en los que aparece su denominación completa. |
| ¿A quién se le asigna una actuación sobre discapacidad? | Actor × disposición de acción | Rol jurídico, verbo rector, modalidad, condición y fuente. La ley y su sector son atributos de la disposición. |

El diseño sigue el criterio de conservar los dos tipos de nodo cuando el dato original es una incidencia. Knoke, Diani, Hollway y Christopoulos analizan redes de dos y más modos, entre ellas la relación de actores e intereses en la política laboral estadounidense. En NormTrace, dos dependencias pueden figurar en la misma ley por razones distintas. Para estudiar corresponsabilidad se conserva la disposición y el papel de cada participante. La coordinación efectivamente realizada requeriría convenios, decisiones, actas u otra evidencia de actuación. [Knoke et al., 2021](https://doi.org/10.1017/9781108985000) · [Aplicaciones empíricas del capítulo 3](https://doi.org/10.1017/9781108985000.004).

Basurto, Kingsley, McQueen, Smith y Weible aplicaron la gramática de Crawford y Ostrom a dos leyes estadounidenses. Frantz y Siddiki desarrollaron una especificación para distinguir el sujeto, la acción, el operador deóntico y el contexto, así como los enunciados regulativos y constitutivos. Aquí se adoptan esas distinciones para codificar leyes en español. El grado y la suma de pesos se reportan conjuntamente, siguiendo la distinción de la literatura de redes ponderadas. Los coeficientes numéricos son decisiones operativas de NormTrace, sometidas a sensibilidad. [Basurto et al., 2010](https://doi.org/10.1177/1065912909334430) · [Frantz y Siddiki, 2021](https://doi.org/10.1111/padm.12719) · [Opsahl, Agneessens y Skvoretz, 2010](https://doi.org/10.1016/j.socnet.2010.03.006).

## Construcción del piloto

La cohorte comprende Inclusión de las Personas con Discapacidad, Salud, Educación, Trabajo, Seguro Social, Movilidad y Seguridad Vial y Vivienda. Se escogieron deliberadamente pasajes que permiten contrastar funciones, formas verbales, órdenes de gobierno y roles. El análisis contiene **28 disposiciones de acción en 25 artículos de seis leyes**, **27 actores o categorías** y **45 participaciones**. Dos son contrapartes potenciales, por lo que 43 participaciones reciben peso positivo en el escenario base. La selección de artículos carece de diseño probabilístico. El número de asignaciones por actor depende, entre otras cosas, de cuántas disposiciones se seleccionaron de cada ley.

En Vivienda se revisó como control el primer párrafo del artículo 3. El principio de inclusión allí expresado carece de un sujeto específico al que ese párrafo encomiende una actuación. El expediente conserva el pasaje y su página. El resultado se circunscribe a ese párrafo. [Control de Vivienda](control_vivienda.json).

Se conservan denominaciones institucionales y categorías en el nivel de precisión del texto. «Sector Salud» tiene su propio nodo. La SCT y la Secretaría de Desarrollo Social conservan las denominaciones que emplea la LGIPD. El Consejo se resuelve dentro de esa ley y el Instituto en la Ley del Seguro Social se resuelve con su definición legal. Para el organismo mencionado por remisión en el artículo 177 de la LGS se retiene el identificador del artículo 172. «Personas empleadoras o sus representantes» expresa sujetos alternativos en la prohibición del artículo 133 de la LFT. Una categoría colectiva equivale a un nodo. La sucesión institucional, el número real de personas, su presupuesto y su desempeño quedan abiertos a investigación con otras fuentes. [Diccionario y localizadores](codificacion.json) · [Bóveda íntegra del corte](https://github.com/Adelasantos12/legaldata-mx/tree/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15).

## Medición

Sea $B_{iu}=1$ si el actor $i$ participa en la disposición de acción $u$ conforme a una evidencia codificada. El grado documental es $k_i=\sum_u B_{iu}$. El conteo computable excluye a las contrapartes potenciales. El índice de responsabilidad formal ponderada es

$$
w_{iu}=B_{iu}\,v_u\,d_u\,r_{iu}, \qquad S_i=\sum_u w_{iu}.
$$

El resultado se expresa en puntos de esta escala. Interpreta la suma como la combinación de **cobertura de disposiciones, tipo de acción textual y papel atribuido** en la muestra. Una puntuación de 4 frente a 2 no acredita el doble de poder, carga de trabajo o exigibilidad. Se incluyen por actor el número de titularidades, de leyes, de funciones y los rangos con empates. [Medidas por actor](medidas_por_actor.csv) · [Todas las participaciones y escenarios](participaciones.csv).

| Componente | Coeficientes del escenario base | Justificación |
|---|---|---|
| Acción, $v$ | **1** para operaciones con un producto o acto identificable, como emitir, expedir, elaborar, supervisar u otorgar. **0.75** para coordinar, garantizar o asegurar. **0.50** para promover, impulsar, fomentar o facilitar. | Gradúa cuánto especifica el verbo sobre la actuación que se podría rastrear. Un objetivo de promoción puede ser jurídicamente obligatorio y sustantivamente decisivo. La ponderación recoge la especificidad prototípica del lema. El objeto y el contexto pueden volver muy concreta una acción de promoción. |
| Modalidad, $d$ | **1** para encargo explícito o futuro normativo adjudicado, obligación y prohibición. **0.75** para atribución enumerada como competencia. **0.50** para facultad potestativa. | Distingue ordenar o prohibir una conducta, habilitar una competencia y dejar discreción sobre el ejercicio. Una prohibición conserva su polaridad en la tabla. Un encargo y una prohibición aportan el mismo peso a la presencia de responsabilidad. |
| Rol, $r$ | **1** para sujeto de la atribución (T). **0.75** para el organismo por cuyo conducto se ejecuta (E). **0.50** para contraparte expresamente nombrada para coordinar o elaborar (C). **0** para contraparte potencial de convenio (P). | Distingue dónde recae el predicado y qué relación establece con los demás actores. Una mención del beneficiario, del sujeto regulado por otra cláusula o de una contraparte posible, por sí sola, no le asigna una responsabilidad operativa. |

Los coeficientes intermedios explicitan un orden de lectura analítico. Sus distancias son convencionales. La calibración externa requeriría una segunda codificación independiente y, si se quisiera explicar ejecución, una variable observada de resultados. A falta de una de esas variables, estimar coeficientes como si fueran efectos empíricos produciría una precisión engañosa.

## Lectura de los verbos y control de errores

1. El programa lee el articulado ordinario ya segmentado. En la cohorte aplica un cribado por fracciones, oraciones y términos temáticos. En la LGIPD admite todo el articulado como candidato. Conserva también los pasajes pendientes. Los resultados automáticos de este paso no ingresan al índice. [Candidatos y estado de lectura](candidatos_para_revision.csv.gz).
2. Una disposición del registro revisado identifica su ley, artículo, fracción o párrafo, fragmentos literales de inicio y cierre, encabezado rector, sujeto y roles. El script exige una coincidencia inequívoca del inicio en el artículo y recupera páginas del pasaje y de la cabecera. Las condiciones y excepciones se pueden consultar en el texto. La obligación patronal del artículo 132, fracción XVI Bis, de la LFT tiene un umbral de más de 50 trabajadores.
3. El algoritmo reconoce lemas y flexiones, operadores explícitos, fórmulas de atribución, negación y futuro normativo en una unidad adjudicada. Recupera el encabezado para infinitivos subordinados y para fracciones nominales. Da prioridad al operador negativo frente a la facultad positiva. Se abstiene ante un verbo desconocido, una lectura ambigua del alcance o una cabecera insuficiente. La clasificación automática de un candidato aún requiere confirmar actor, objeto, condiciones y alcance. [Algoritmo y diccionario verbal completo](algoritmo_verbos.py).
4. Una misma actuación con varios verbos coordinados recibe una sola incidencia. En la base se conserva el mayor coeficiente de esa cadena. El escenario de mínimo verbal evalúa la elección contraria. Si los predicados tienen objetos distintos, se separan. El artículo 175 de la LGS produce una unidad para establecer normas y otra para coordinar, supervisar y evaluar su cumplimiento. En el artículo 8, fracción I, de la LGIPD, el rector es la facultad de celebrar convenios y la promoción es su finalidad.
5. La reproducción verifica los localizadores y compara la modalidad del algoritmo con la lectura registrada. El cribado produjo **511 fragmentos candidatos**, con **141** clasificaciones verbales provisionales y **370** abstenciones. Esos conteos corresponden a fragmentos del cribado, que pueden partir o agrupar unidades de manera distinta al registro revisado. Las 28 disposiciones seleccionadas se usaron para diseñar y comprobar las reglas. Tres controles textuales adicionales de la LGIPD, en sus artículos 9, 13 y 30, comprueban la abstención ante dos formulaciones sin sujeto operativo expreso y el reconocimiento de un encargo de implementación. No constituyen una prueba ciega de precisión ni una medida de exhaustividad.

## Ejemplo verificable y sensibilidad

En el primer párrafo del artículo 10 de la LGIPD, emitir la clasificación nacional de discapacidades corresponde a la Secretaría de Salud, en coordinación con el Consejo. Se codifican $v=1$ y $d=1$. Salud recibe **1** y el Consejo **0.50** por esa unidad. En el segundo párrafo se asigna al Sector Salud la expedición de un certificado. Se conserva otro sujeto y otra actuación. La página del PDF enlazado se refiere a la edición utilizada en el corte. El Markdown cita una revisión inmutable. [Artículo 10 en el texto congelado](https://github.com/Adelasantos12/legaldata-mx/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15/236_LGIPD.md#artículo-10) · [Pasajes y páginas](mandatos.csv).

| Actor | Participaciones documentales | Puntos base | Roles de titular |
|---|---:|---:|---:|
| Secretaría de Salud | 6 | 5.00 | 6 |
| Consejo Nacional para el Desarrollo y la Inclusión de las Personas con Discapacidad | 5 | 3.75 | 4 |
| Gobiernos de las entidades federativas | 4 | 2.50 | 4 |
| Autoridades educativas en su ámbito de competencia | 3 | 2.50 | 3 |

Se publican ocho escenarios. El **binario** asigna una unidad por participación computable. **Sólo titulares** conserva únicamente el rol T. **Sin peso verbal** fija $v=1$. **Sin peso modal** fija $d=1$. **Mínimo verbal** usa el menor coeficiente de los verbos coordinados. **Coordinación paritaria** eleva C al peso de T. **Reparto por disposición** distribuye un total $v_ud_u$ entre sus participantes en proporción a $r_{iu}$, lo que evita que enumerar más actores aumente el total de esa disposición. El octavo escenario es la propia base. El reparto captura una hipótesis de contribución compartida, incluso en enunciados con sujetos alternativos.

Salud y el Consejo ocupan los dos primeros puestos en los ocho escenarios del piloto. El Consejo pasa de **3.75 a 4.25** cuando se equipara la coordinación a la titularidad. Los gobiernos estatales y las autoridades educativas empatan en la base, mientras que por conteo binario aparecen en tercer y cuarto lugar, respectivamente. Las diferencias entre los demás rangos se pueden consultar en la tabla descargable.

## Menciones federales y visualización

La vista federal nominal se construye sobre **43,389 artículos ordinarios de 315 instrumentos**. Las 22 denominaciones provienen del artículo 26 de la LOAPF. Se busca la forma completa con límites de palabra, sin distinguir mayúsculas, conservando acentos y unificando espacios de fin de línea. Se excluyen sufijos territoriales inmediatos como «del Estado de» y «de la Ciudad de México». Siglas, nombres históricos y referencias como «la Secretaría» pueden producir omisiones. Una dependencia puede aparecer en una definición o en el nombre de otra disposición. Cada vínculo retiene los artículos y páginas para adjudicación. Hay **891 pares ley–dependencia** en **265 leyes**, **3,122 incidencias artículo–dependencia** y **4,247 menciones**. Las 50 leyes sin coincidencias quedan como nodos. Al retirar el artículo 26 del catálogo como observación subsisten los 891 pares. [Menciones por artículo y primer contexto](menciones_por_articulo.csv.gz) · [LOAPF, artículo 26](https://github.com/Adelasantos12/legaldata-mx/blob/fd987be82e7873b391af5fbdf20182b3309ed8cd/boveda/2026-12-15/251_LOAPF.md#artículo-26).

La vista circular agrupa por sector las leyes y las disposiciones de origen. El grafo de actores utiliza dos anillos para distinguir los modos. Las posiciones sirven para leer la figura. La geometría no interviene en la puntuación. Se mantienen direcciones para remisiones y vínculos de incidencia con atributo de rol para el piloto de actores.

[Gephi Lite con la red de responsabilidades](https://lite.gephi.org/?file=https%3A%2F%2Fadelasantos12.github.io%2Flegaldata-mx%2Fgephi%2Fmandatos-discapacidad.gexf) abre el grafo completo. En escritorio se puede abrir el GEXF con **Archivo → Abrir**. El archivo contiene colores, posiciones, roles y pesos para conservar el círculo al abrirlo. El atlas de remisiones también exporta la vista filtrada en GEXF. [Seis grafos GEXF](../gephi/) · [Documentación de Gephi Lite](https://docs.gephi.org/lite/user-manual/share-graph-as-url/).

## Reproducción

Desde el directorio del atlas y con la extracción completa del corte en el directorio indicado, ejecutar con Python 3.10 o posterior. El primer comando usa las tablas originales y el articulado paginado. El segundo produce seis archivos GEXF. El tercero verifica los pesos y la concordancia con los grafos.

```sh
python3 actores/medir_actores.py --raiz /ruta/a/la/medicion_extraida
python3 exportar_gephi.py
python3 actores/verificar.py
```

La API del algoritmo admite una disposición individual y su encabezado. El registro de los dos modos y la puntuación usan siempre la adjudicación documentada del actor. [Extracción y medición](medir_actores.py) · [Resultados numéricos](resumen.json) · [Instrucciones de reproducción de la medición federal](../../REPRODUCIR.md).

