# Run from the repository root. No contributed R packages are required.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(all(args %in% c("--resimulate", "--serial")))
dir.create("results", showWarnings = FALSE)
dir.create("figures", showWarnings = FALSE)
source("R/network.R", encoding = "UTF-8")
source("R/cycles.R", encoding = "UTF-8")
laws <- read_data("instruments")
edges <- read_data("edges")
additions <- read_data("enumerations")
labels <- read_data("sector_labels")
decree <- read_data("decree")
stopifnot(nrow(laws) == 315L, !anyDuplicated(laws$id), sum(as.integer(edges$mentions)) == 6826L,
          all(laws$sector %in% labels$sector), nrow(additions) == 14L)
fields <- c("source", "article", "target")
audited <- rbind(edges[fields], additions[fields])
models <- list(nominal = edges[fields], audited = audited)
outputs <- list()
summaries <- list()
draw_list <- list()
workers <- if ("--serial" %in% args) 1L else 4L
for (name in names(models)) {
  current <- models[[name]]
  outputs[[name]] <- network(current, laws, labels$sector, name)
  x <- prepare_cycles(current)
  if ("--resimulate" %in% args) {
    draws <- run_cycles(x, name, workers)
  } else {
    draws <- read.csv(file.path("data", paste0("seeded_", name, ".csv")))
    save_table(draws, paste0(name, "_draws"))
  }
  draw_list[[name]] <- draws
  summaries[[name]] <- describe_draws(x, draws, name)
}
cy <- do.call(rbind, summaries)
save_table(cy, "four_cycles")
stopifnot(identical(as.integer(cy$observed), c(5384L, 5881L)),
          outputs$nominal$metrics$cross == 3236L, outputs$audited$metrics$cross == 3250L,
          outputs$nominal$metrics$law_pairs == 2405L, outputs$audited$metrics$law_pairs == 2418L)
checked_decree <- decree_check(edges, audited, laws, decree, additions)
source("R/pairs.R", encoding = "UTF-8")
pair_table <- do.call(rbind, lapply(names(models), function(n) audit_pairs(models[[n]], laws, n)))
save_table(data.frame(scenario = names(models), pair_table), "cycle_origins")
source("R/figures.R", encoding = "UTF-8")
writeLines(capture.output(sessionInfo()), "results/R-session.txt")
print(cy, row.names = FALSE)
