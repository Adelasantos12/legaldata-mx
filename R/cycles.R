# An article and two distinct destinations supply one occurrence of a destination pair.
prepare_cycles <- function(e) {
  key <- node_key(e$source, e$article)
  keep <- duplicated(key) | duplicated(key, fromLast = TRUE)
  e <- e[keep, ]
  key <- key[keep]
  rows <- match(key, unique(key))
  targets <- sort(unique(e$target))
  cols <- match(e$target, targets)
  groups <- split(seq_along(rows), rows)
  ix <- do.call(cbind, lapply(groups, combn, m = 2))
  list(rows = rows, cols = cols, forbidden = match(e$source, targets, nomatch = 0L),
       ix = unname(ix), nr = max(rows), nc = length(targets), groups = groups)
}
pair_codes <- function(a, b, nc) pmin(a, b) + (pmax(a, b) - 1L) * nc
cycle_count <- function(cols, x) {
  counts <- tabulate(pair_codes(cols[x$ix[1L, ]], cols[x$ix[2L, ]], x$nc))
  sum(counts * (counts - 1) / 2)
}
swap_batch <- compiler::cmpfun(function(cols, occupied, rows, own, proposed_a, proposed_b) {
  accepted <- 0L
  for (t in seq_along(proposed_a)) {
    a <- proposed_a[t]
    b <- proposed_b[t]
    i <- rows[a]
    j <- rows[b]
    u <- cols[a]
    v <- cols[b]
    if (i == j || u == v || v == own[a] || u == own[b] || occupied[i, v] || occupied[j, u]) next
    occupied[i, u] <- occupied[j, v] <- FALSE
    occupied[i, v] <- occupied[j, u] <- TRUE
    cols[a] <- v
    cols[b] <- u
    accepted <- accepted + 1L
  }
  list(cols = cols, occupied = occupied, accepted = accepted)
})
simulate_chain <- function(seed, x, draws = 250L) {
  RNGkind("Mersenne-Twister", "Inversion", "Rejection")
  set.seed(seed)
  m <- length(x$cols)
  occupied <- matrix(FALSE, nrow = x$nr, ncol = x$nc)
  occupied[cbind(x$rows, x$cols)] <- TRUE
  state <- list(cols = x$cols, occupied = occupied)
  advance <- function(state, n) {
    a <- sample.int(m, n, replace = TRUE)
    # Draw two distinct labelled edges uniformly. Rejected proposals count as steps.
    b <- sample.int(m - 1L, n, replace = TRUE)
    b <- b + as.integer(b >= a)
    swap_batch(state$cols, state$occupied, x$rows, x$forbidden, a, b)
  }
  state <- advance(state, 50L * m)
  out <- data.frame(seed = seed, draw = seq_len(draws), cycles = NA_real_,
                    accepted = NA_integer_, attempted = 5L * m)
  for (i in seq_len(draws)) {
    state <- advance(state, out$attempted[i])
    out$cycles[i] <- cycle_count(state$cols, x)
    out$accepted[i] <- state$accepted
  }
  stopifnot(identical(tabulate(state$cols, x$nc), tabulate(x$cols, x$nc)),
            all(rowSums(state$occupied) == tabulate(x$rows, x$nr)),
            !any(state$cols == x$forbidden), sum(state$occupied) == m)
  out
}
run_cycles <- function(x, name, workers) {
  seeds <- 20261215L + 0:3
  work <- function(seed) simulate_chain(seed, x)
  if (.Platform$OS.type == "windows" || workers == 1L) {
    runs <- lapply(seeds, work)
  } else {
    runs <- parallel::mclapply(seeds, work, mc.cores = min(4L, workers), mc.set.seed = FALSE)
  }
  stopifnot(all(vapply(runs, is.data.frame, logical(1))))
  d <- do.call(rbind, runs)
  save_table(d, paste0(name, "_draws"))
  d
}
describe_draws <- function(x, d, name) {
  stat <- data.frame(scenario = name, articles = x$nr, targets = x$nc, edges = length(x$cols),
                     observed = cycle_count(x$cols, x), simulated = nrow(d), mean = mean(d$cycles),
                     min = min(d$cycles), p025 = unname(quantile(d$cycles, .025)),
                     p975 = unname(quantile(d$cycles, .975)), max = max(d$cycles))
  by_chain <- do.call(rbind, lapply(split(d, d$seed), function(s)
    data.frame(seed = s$seed[1], mean = mean(s$cycles), minimum = min(s$cycles),
               maximum = max(s$cycles), acceptance = sum(s$accepted) / sum(s$attempted),
               lag1 = unname(acf(s$cycles, lag.max = 1, plot = FALSE)$acf[2]))))
  save_table(by_chain, paste0(name, "_chain_checks"))
  stat
}
