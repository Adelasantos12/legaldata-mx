# Count recurrent target pairs linking articles in the same and in different instruments.
audit_pairs <- function(e, laws, scenario) {
  x <- prepare_cycles(e)
  key <- node_key(e$source, e$article)
  filtered <- e[duplicated(key) | duplicated(key, fromLast = TRUE), ]
  a <- x$ix[1L, ]
  b <- x$ix[2L, ]
  lo <- pmin(filtered$target[a], filtered$target[b])
  hi <- pmax(filtered$target[a], filtered$target[b])
  by_law <- aggregate(rep.int(1L, length(a)), list(first = lo, second = hi, source = filtered$source[a]), sum)
  by_law$same <- choose(by_law$x, 2)
  totals <- aggregate(cbind(x, same) ~ first + second, data = by_law, sum)
  names(totals)[3:4] <- c("articles", "within_source")
  totals$total_cycles <- choose(totals$articles, 2)
  totals$between_sources <- totals$total_cycles - totals$within_source
  totals <- totals[order(-totals$total_cycles, totals$first, totals$second), ]
  titles <- setNames(laws$title, laws$id)
  totals$title_1 <- unname(titles[totals$first])
  totals$title_2 <- unname(titles[totals$second])
  stopifnot(sum(totals$total_cycles) == cycle_count(x$cols, x))
  save_table(totals[totals$total_cycles > 0, ], paste0(scenario, "_repeated_pairs"))
  c(all = sum(totals$total_cycles), same_source = sum(totals$within_source),
    different_sources = sum(totals$between_sources))
}
