# Equivalencia de cuatro ciclos para la incidencia binaria en dos modos.
# El artículo ocupa las filas de la matriz de incidencia y la norma citada las columnas.
suppressPackageStartupMessages(library(igraph))
suppressPackageStartupMessages(library(netrics))
d <- "resultados/diciembre"
ins <- read.csv(file.path(d,"control_segmentacion.csv"), fileEncoding="UTF-8-BOM", colClasses="character")
inc <- read.csv(file.path(d,"incidencias.csv"), fileEncoding="UTF-8-BOM", colClasses="character")
sel <- ins$id[ins$estado_catalogo %in% c("seleccionado","transición gradual")]
inc <- inc[inc$ley_origen %in% sel & inc$ley_destino %in% sel, ]
calc <- function(e, vista, min_grado) {
  a <- table(e$id_articulo)
  e <- e[e$id_articulo %in% names(a[a >= min_grado]), ]
  B <- as.matrix(table(e$id_articulo, e$ley_destino)); B <- 1L*(B>0)
  rownames(B) <- paste0("A:",rownames(B)); colnames(B) <- paste0("N:",colnames(B))
  G <- graph_from_biadjacency_matrix(B, directed=FALSE, weighted=NULL)
  c4 <- as.numeric(netrics::net_by_equivalency(G))
  k <- crossprod(B); diag(k) <- 0
  num <- sum(k*(k-1)); den <- num+sum(k*(matrix(colSums(B),ncol(B),ncol(B))-k))
  check <- num/den
  stopifnot(abs(check-c4)<1e-10)
  data.frame(capa=vista,grado_minimo=min_grado,articulos=nrow(B),destinos=ncol(B),incidencias=sum(B),
             ciclos_cuatro=num/4,equivalencia_netrics=c4,version_netrics=as.character(packageVersion("netrics")))
}
out <- do.call(rbind,lapply(c("nominal_completa","sin_localizador_reconocido"), function(v) {
 e <- if(v=="nominal_completa") inc else inc[as.integer(inc$menciones)>as.integer(inc$con_localizador),]
 do.call(rbind,lapply(c(1,2),function(n) calc(e,v,n)))
}))
write.csv(out,file.path(d,"cohesion_cuatro_ciclos.csv"),row.names=FALSE, fileEncoding="UTF-8")
print(out)
