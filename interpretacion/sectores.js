const matriz = document.querySelector("[data-matriz]");
if (matriz) {
  const origen = matriz.querySelector("#sector-origen");
  const destino = matriz.querySelector("#sector-destino");
  const salida = matriz.querySelector(".readout");
  const filas = Array.from(matriz.querySelectorAll("tbody tr"));
  const nombres = Array.from(origen.options, opcion => opcion.textContent);
  const datos = filas.map(fila => Array.from(fila.querySelectorAll("td"), celda => Number(celda.dataset.n)));
  const sumar = valores => valores.reduce((total, valor) => total + valor, 0);
  const envia = datos.map(sumar);
  const recibe = nombres.map((_, i) => sumar(datos.map(fila => fila[i])));
  const numero = new Intl.NumberFormat("es-MX");
  const porcentaje = new Intl.NumberFormat("es-MX", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });
  let activa;
  function mostrar() {
    const i = Number(origen.value);
    const j = Number(destino.value);
    const n = datos[i][j];
    if (activa) activa.classList.remove("sel");
    activa = filas[i].querySelectorAll("td")[j];
    activa.classList.add("sel");
    const proporcionFila = porcentaje.format(n / envia[i]);
    const proporcionColumna = porcentaje.format(n / recibe[j]);
    const direccion = i === j ? " Ambas materias coinciden." : " En sentido inverso hay " + numero.format(datos[j][i]) + ".";
    salida.textContent = nombres[i] + " → " + nombres[j] + ". " + numero.format(n) + " incidencias. Representan el " + proporcionFila + " de las " + numero.format(envia[i]) + " emitidas por el origen y el " + proporcionColumna + " de las " + numero.format(recibe[j]) + " recibidas por el destino." + direccion;
  }
  origen.addEventListener("change", mostrar);
  destino.addEventListener("change", mostrar);
  matriz.querySelector("tbody").addEventListener("click", evento => {
    const celda = evento.target.closest("td[data-columna]");
    if (!celda) return;
    origen.value = celda.parentElement.dataset.fila;
    destino.value = celda.dataset.columna;
    mostrar();
  });
  matriz.querySelector(".selectors").hidden = false;
  mostrar();
}
