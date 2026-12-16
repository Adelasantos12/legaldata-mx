read_data <- function(name) {
  read.csv(file.path("data", paste0(name, ".csv")), colClasses = "character",
           fileEncoding = "UTF-8", na.strings = "", check.names = FALSE)
}
save_table <- function(x, name) {
  write.csv(x, file.path("results", paste0(name, ".csv")), row.names = FALSE, na = "")
}
node_key <- function(source, article) paste(source, article, sep = "::")
edge_matrix <- function(e, laws, sectors) {
  s <- setNames(laws$sector, laws$id)
  table(factor(s[e$source], levels = sectors), factor(s[e$target], levels = sectors))
}
shares <- function(m) {
  n <- sum(m)
  c(cross_share = 1 - sum(diag(m)) / n,
    within_share = sum(diag(m)) / n,
    marginal_within = sum((rowSums(m) / n) * (colSums(m) / n)))
}
network <- function(e, laws, sectors, scenario) {
  sector <- setNames(laws$sector, laws$id)
  key <- node_key(e$source, e$article)
  cross <- unname(sector[e$source] != sector[e$target])
  m <- edge_matrix(e, laws, sectors)
  stopifnot(!anyNA(cross), !anyDuplicated(data.frame(key, target = e$target)),
            all(e$source != e$target), sum(m) == nrow(e))
  pairs <- unique(e[c("source", "target")])
  ids <- laws$id
  rank <- data.frame(id = ids, title = laws$title,
                     received = tabulate(match(e$target, ids), length(ids)),
                     external = tabulate(match(e$target[cross], ids), length(ids)))
  rank <- rank[order(-rank$received, rank$id), ]
  metrics <- data.frame(scenario, laws = nrow(laws), ordinary_articles = sum(as.integer(laws$ordinary_articles)),
                        source_instruments = length(unique(e$source)), active_articles = length(unique(key)),
                        targets = length(unique(e$target)), incidences = nrow(e), cross = sum(cross),
                        law_pairs = nrow(pairs), cross_law_pairs = sum(sector[pairs$source] != sector[pairs$target]),
                        occupied_cross_cells = sum(m[row(m) != col(m)] > 0), as.list(shares(m)))
  cells <- as.data.frame(m)
  names(cells) <- c("source_sector", "target_sector", "n")
  bysector <- data.frame(sector = sectors, emitted = unname(rowSums(m)), received = unname(colSums(m)),
                         external = unname(rowSums(m) - diag(m)))
  bysector$cross_share <- bysector$external / bysector$emitted
  removing <- do.call(rbind, lapply(c(0, 1, 3, 5, 10), function(k) {
    removed <- e$target %in% head(rank$id, k)
    data.frame(top_k = k, dropped = sum(removed), dropped_external = sum(removed & cross),
               remaining = sum(!removed), remaining_external = sum(!removed & cross),
               remaining_cross_share = mean(cross[!removed]))
  }))
  # Subtract all edges incident to one statute from the same fixed 12 x 12 table.
  loo <- do.call(rbind, lapply(ids, function(id) {
    keep <- e$source == id | e$target == id
    v <- shares(m - edge_matrix(e[keep, , drop = FALSE], laws, sectors))
    data.frame(id, t(v), excess_within = unname(v[2] - v[3]))
  }))
  output <- list(metrics = metrics, sector_pairs = cells, sectors = bysector,
                 recipients = rank, delete_targets = removing, leave_one_out = loo)
  for (nm in names(output)) save_table(output[[nm]], paste(scenario, nm, sep = "_"))
  output
}
decree_check <- function(e, amended, laws, decree, additions) {
  target <- unique(additions$target[grepl("Nacional de Procedimientos Civiles y Familiares",
                                         additions$target_title, ignore.case = TRUE)])
  stopifnot(length(target) == 1L)
  matches <- match(decree$catalogue_id, laws$id)
  count <- function(x) as.integer(table(factor(x$source[x$target == target], levels = laws$id)))
  result <- transform(decree, exact_identity = !is.na(matches),
                      articles_nominal = count(e)[matches], articles_audited = count(amended)[matches])
  save_table(result, "decree_crosswalk")
  stopifnot(nrow(result) == 68, sum(result$exact_identity) == 67,
            sum(result$articles_nominal > 0, na.rm = TRUE) == 62,
            sum(result$articles_audited > 0, na.rm = TRUE) == 67)
  result
}
