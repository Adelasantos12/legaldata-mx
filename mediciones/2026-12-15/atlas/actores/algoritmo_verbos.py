"""Reglas de NormTrace para una proposición y su encabezado rector en español."""
import re

# Formas flexionadas y pesos de trazabilidad operativa. Las claves son lemas.
FORMAS = {
    "emitir": (1, r"emitir(?:á[n]?)?"), "expedir": (1, r"expedir(?:á[n]?)?"),
    "establecer": (1, r"establecer(?:á[n]?)?"), "elaborar": (1, r"elaborar(?:á[n]?)?"),
    "diseñar": (1, r"diseñar(?:á[n]?)?"), "ejecutar": (1, r"ejecutar(?:á[n]?)?"),
    "implementar": (1, r"implementar(?:á[n]?)?"), "evaluar": (1, r"evaluar(?:á[n]?)?"),
    "supervisar": (1, r"supervisar(?:á[n]?)?"), "contar con": (1, r"contar(?:á[n]?)?(?=(?:\s+con\b|,\s+en\b))"),
    "negarse": (1, r"negarse|se\s+negará[n]?"), "desarrollar": (1, r"desarrollar(?:á[n]?)?"),
    "celebrar": (1, r"celebrar(?:á[n]?)?"), "llevar a cabo": (1, r"llevar(?:á[n]?)?\s+a\s+cabo"),
    "otorgar": (1, r"otorgar(?:á[n]?)?"), "ofrecer": (1, r"ofrecer(?:á[n]?)?"),
    "proporcionar": (1, r"proporcionar(?:á[n]?)?"), "financiar": (1, r"financiar(?:á[n]?)?"),
    "publicar": (1, r"publicar(?:á[n]?)?"), "inspeccionar": (1, r"inspeccionar(?:á[n]?)?"),
    "sancionar": (1, r"sancionar(?:á[n]?)?"), "resolver": (1, r"resolver(?:á[n]?)?"),
    "autorizar": (1, r"autorizar(?:á[n]?)?"), "suscribir": (1, r"suscribir(?:á[n]?)?"),
    "prestar": (1, r"prestar(?:á[n]?)?"), "registrar": (1, r"registrar(?:á[n]?)?"),
    "formular": (1, r"formular(?:á[n]?)?"), "presentar": (1, r"presentar(?:á[n]?)?"),
    "adoptar": (1, r"adoptar(?:á[n]?)?"), "inscribir": (1, r"inscribir(?:á[n]?)?"),
    "vigilar": (1, r"vigilar(?:á[n]?)?"), "administrar": (1, r"administrar(?:á[n]?)?"),
    "coordinar": (.75, r"coordinar(?:á[n]?)?"), "garantizar": (.75, r"garantizar(?:á[n]?)?"),
    "asegurar": (.75, r"asegurar(?:á[n]?)?"), "articular": (.75, r"articular(?:á[n]?)?"),
    "promover": (.5, r"promover(?:á[n]?)?"), "impulsar": (.5, r"impulsar(?:á[n]?)?"),
    "fomentar": (.5, r"fomentar(?:á[n]?)?"), "facilitar": (.5, r"facilitar(?:á[n]?)?"),
}
PESOS_MODO = {"encargo": 1, "prohibición": 1, "competencia": .75, "facultad": .5}
PESOS_ROL = {"T": 1, "E": .75, "C": .5, "P": 0}
ESCENARIOS = ("base", "binario", "solo_titulares", "sin_peso_verbal", "sin_peso_modal", "minimo_verbal", "coordinacion_paritaria", "reparto_por_disposicion")
EXPRESION = re.compile(r"\b(?:" + "|".join("(?P<v%d>%s)" % (i, v[1]) for i, v in enumerate(FORMAS.values())) + r")\b", re.I)
LEMAS = list(FORMAS)
FUTURO = re.compile(r"(?:rá|rán)(?:\s+a\s+cabo)?$", re.I)
PROHIB = re.compile(r"\b(?:queda[n]?\s+prohibid[oa]s?|se\s+prohíbe[n]?|(?:no|en ningún caso)\s+(?:se\s+)?(?:podrá[n]?|puede[n]?))\b", re.I)
FACULTAD = re.compile(r"\b(?:podrá[n]?|puede[n]?|se faculta a)\b", re.I)
DEBER = re.compile(r"\b(?:son obligaciones|deberá[n]?|debe[n]?|está[n]? obligad[oa]s? a|tendrá[n]? la obligación de)\b", re.I)
ATRIB = re.compile(r"\b(?:tendrá[n]? las siguientes atribuciones|corresponde[^:;]{0,100} atribuciones|son atribuciones)\b", re.I)
AMBIGUA = re.compile(r"\b(?:(?:podrá[n]?|puede[n]?) no|no (?:se )?(?:deberá[n]?|debe[n]?)|salvo que|a menos que)\b", re.I)
FINALIDAD = re.compile(r"^(?:con (?:el (?:propósito|objeto|fin)|la finalidad) de|para)\b[^,]+,\s*", re.I)
SUBORDINADA = re.compile(r",\s*(?:la[s]? cual(?:es)?|el cual|que tendrá|a fin de|con base en)\b", re.I)
ENLACE = re.compile(r"\s*(?:,|,\s*[ey]|[ey])\s*", re.I)

def evaluar(texto, encabezado=""):
    """Devuelve un candidato. La atribución del actor es una decisión separada."""
    if re.search(r"\b(?:salvo que|a menos que)\b", texto, re.I):
        return {"estado":"revisión","motivo":"excepción que puede condicionar el alcance"}
    principal = SUBORDINADA.split(FINALIDAD.sub("", texto), 1)[0]
    # La facultad de convenir es la acción rectora. La finalidad va en la fracción.
    if re.search(r"\b(?:podrá[n]?|deberá[n]?|puede[n]?|debe[n]?)\s+(?:celebrar|suscribir)\b", encabezado, re.I):
        principal = encabezado
    matches = list(EXPRESION.finditer(principal))
    cabeza = matches[0] if matches and matches[0].start() == 0 else None
    if cabeza is None:
        for m in matches:
            previo = principal[:m.start()]
            if FUTURO.search(m.group()) or re.search(r"\b(?:podrá[n]?|deberá[n]?|puede[n]?|debe[n]?)\s+$", previo, re.I):
                cabeza = m
                break
    # Una fracción nominal toma la acción del encabezado (p. ej. LGMSV 52 III).
    if cabeza is None and encabezado and re.match(r"^(?:Un[ao]?|Los|Las|El|La)\s", texto, re.I):
        r = evaluar(encabezado)
        if r["estado"] == "clasificado":
            return dict(r, origen="encabezado nominal")
    if cabeza is None:
        return {"estado": "revisión", "motivo": "sin predicado rector reconocido"}
    segmento = encabezado + " " + principal[:cabeza.end()]
    if AMBIGUA.search(segmento):
        return {"estado": "revisión", "motivo": "alcance de negación o excepción"}
    if PROHIB.search(segmento):
        modo = "prohibición"
    elif DEBER.search(segmento):
        modo = "encargo"
    elif FACULTAD.search(segmento):
        modo = "facultad"
    elif ATRIB.search(segmento):
        modo = "competencia"
    elif FUTURO.search(cabeza.group()) or re.search(r"\b(?:realizará[n]?|ofrecerá[n]?)\b", encabezado, re.I):
        modo = "encargo"
    else:
        return {"estado": "revisión", "motivo": "acción sin operador rector identificable"}
    grupo = [cabeza]
    for m in matches[matches.index(cabeza)+1:]:
        if not ENLACE.fullmatch(principal[grupo[-1].end():m.start()]):
            break
        grupo.append(m)
    verbos = [LEMAS[int(m.lastgroup[1:])] for m in grupo]
    valores = [FORMAS[v][0] for v in verbos]
    return {"estado": "clasificado", "origen": "encabezado potestativo" if principal == encabezado else "disposición",
            "modo": modo, "verbos": verbos, "v": max(valores), "v_min": min(valores), "d": PESOS_MODO[modo]}

def ponderaciones(lectura, rol):
    v, d, r = lectura["v"], lectura["d"], PESOS_ROL[rol]
    return dict(base=v*d*r, binario=int(rol != "P"), solo_titulares=v*d*int(rol == "T"),
                sin_peso_verbal=d*r, sin_peso_modal=v*r, minimo_verbal=lectura["v_min"]*d*r,
                coordinacion_paritaria=v*d*(1 if rol=="C" else r))


if __name__ == "__main__":
    import argparse
    import json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("texto", help="Una unidad de acción ya segmentada")
    p.add_argument("--encabezado", default="")
    p.add_argument("--rol", choices=PESOS_ROL)
    args = p.parse_args()
    resultado = evaluar(args.texto, args.encabezado)
    if args.rol and resultado["estado"] == "clasificado":
        resultado["pesos"] = ponderaciones(resultado, args.rol)
    print(json.dumps(resultado,ensure_ascii=False,indent=2))
