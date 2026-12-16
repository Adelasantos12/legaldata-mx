/** Comprueba los enlaces que generan los propios visores contra los encabezados del corte. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";
import { gunzipSync } from "node:zlib";

const [carpetaLectura, carpetaAtlas = dirname(fileURLToPath(import.meta.url))] = process.argv.slice(2);
if (!carpetaLectura) throw new Error("Se requiere la ruta del directorio de lectores HTML");
const raiz = new URL("https://adelasantos12.github.io/legaldata-mx/");
const documentos = new Map();

function cargarVisor(nombre) {
  const html = readFileSync(join(carpetaAtlas, nombre), "utf8");
  const fuente = html.match(/const raizDelCorte = [^\n]+\nfunction enlaceAlTexto\([\s\S]+?\n}/);
  assert.ok(fuente, nombre + " carece de la función de enlace al artículo");
  const enlace = vm.runInNewContext(fuente[0] + "\nenlaceAlTexto", {}, {timeout: 1000});
  const contenido = html.match(/<script id="datos" type="application\/octet-stream">([^<]+)<\/script>/);
  const datos = JSON.parse(gunzipSync(Buffer.from(contenido[1].trim(), "base64")).toString("utf8"));
  return {
    datos,
    comprobar(rutaMarkdown, numero) {
      const url = new URL(enlace(rutaMarkdown, numero), new URL(nombre, raiz));
      assert.equal(url.origin, raiz.origin);
      const nombreLector = basename(rutaMarkdown, ".md") + ".html";
      assert.equal(decodeURIComponent(url.pathname), raiz.pathname + "lectura/" + nombreLector);
      if (!documentos.has(nombreLector)) {
        const texto = readFileSync(join(resolve(carpetaLectura), nombreLector), "utf8");
        assert.ok(texto.includes('href="../' + rutaMarkdown + '" download'), nombreLector);
        const ids = Array.from(texto.matchAll(/<h[1-6] id="([^"]+)">/g), m => m[1]);
        assert.equal(new Set(ids).size, ids.length, nombreLector + " contiene anclas duplicadas");
        documentos.set(nombreLector, new Set(ids));
      }
      if (numero === undefined) assert.equal(url.hash, "");
      else assert.ok(documentos.get(nombreLector).has(decodeURIComponent(url.hash.slice(1))), url.href);
      return url.pathname + url.hash;
    }
  };
}

const federal = cargarVisor("red_federal.html");
const actores = cargarVisor("actores/index.html");
const citantes = new Set();
let incidencias = 0;
for (const ley of federal.datos.nodes) federal.comprobar(ley[6]);
for (const [origen, , filas] of federal.datos.edges) {
  for (const [numero] of filas) {
    citantes.add(federal.comprobar(federal.datos.nodes[origen][6], numero));
    incidencias++;
  }
}
const articulosMencion = new Set();
let paresMencion = 0;
for (const [ley, , filas] of actores.datos.pares) {
  for (const [numero] of filas) {
    articulosMencion.add(actores.comprobar(actores.datos.leyes[ley][2], numero));
    paresMencion++;
  }
}
for (const mandato of actores.datos.mandatos) {
  actores.comprobar(actores.datos.leyes[mandato.ley][2], mandato.articulo);
}
actores.comprobar(actores.datos.leyes[actores.datos.control.ley][2], "3");
const resultado = {
  incidencias, articulosCitantes: citantes.size, paresArticuloDependencia: paresMencion,
  articulosConMencion: articulosMencion.size, actuaciones: actores.datos.mandatos.length
};
assert.equal(incidencias, federal.datos.counts.incidencias);
assert.equal(citantes.size, federal.datos.counts.articulos_citantes);
console.log(JSON.stringify(resultado, null, 2));

