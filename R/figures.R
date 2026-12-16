# Three figures in two archival formats. Both draw from the same result tables.
ink <- "#172C37"
muted <- "#536774"
teal <- "#087F76"
rust <- "#AB492B"
gridcol <- "#D9E3E5"
draw_files <- function(stub, width, height, draw) {
  for (ext in c("pdf", "png")) {
    path <- file.path("figures", paste0(stub, ".", ext))
    if (ext == "pdf") {
      grDevices::pdf(path, width = width, height = height, family = "Helvetica",
                     useDingbats = FALSE, title = stub)
    } else {
      grDevices::png(path, width = width, height = height, units = "in", res = 330,
                     type = if (capabilities("cairo")) "cairo" else getOption("bitmapType"))
    }
    par(family = "sans", col = ink, fg = ink, col.axis = muted, las = 1, xaxs = "i", yaxs = "i")
    tryCatch(draw(), finally = dev.off())
  }
}
sector_plot <- function() {
  d <- merge(outputs$nominal$sectors, labels)
  d <- d[order(d$cross_share), ]
  yy <- seq_len(nrow(d))
  par(mar = c(3.4, 13.5, 2.2, 3.8), mgp = c(2, .45, 0))
  plot.new()
  plot.window(c(0, 105), c(.35, nrow(d) + .8))
  abline(v = seq(0, 100, 25), col = gridcol)
  abline(v = 50, col = muted, lty = 2)
  segments(0, yy, d$cross_share * 100, yy, col = "#9FBEBB", lwd = 2)
  points(d$cross_share * 100, yy, pch = 21, bg = teal, col = teal, cex = .92)
  axis(2, at = yy, labels = d$short, tick = FALSE, cex.axis = .79, col.axis = ink)
  axis(1, at = seq(0, 100, 25), labels = paste0(seq(0, 100, 25), "%"), tck = -.015, cex.axis = .85)
  title(xlab = "Share of outgoing article-to-instrument references", cex.lab = .9)
  text(105, yy, format(d$emitted, big.mark = ",", trim = TRUE), pos = 4, xpd = NA, cex = .76)
  text(105, max(yy) + .65, "Total", pos = 4, xpd = NA, cex = .77, font = 2)
}
draw_files("figure_1_sectors", 7.2, 4.65, sector_plot)
target_plot <- function() {
  d <- outputs$nominal$delete_targets
  par(mfrow = c(2, 1), mar = c(2.5, 4.0, 1.7, 1.8), mgp = c(1.9, .45, 0))
  panels <- list(100 * d$dropped_external / outputs$nominal$metrics$cross, 100 * d$remaining_cross_share)
  top <- c("A   Share of all cross-sector references removed", "B   Cross-sector share among the remaining references")
  for (i in 1:2) {
    limits <- if (i == 1) c(0, 57) else c(0, 66)
    ticks <- if (i == 1) c(0, 25, 50) else c(0, 25, 50)
    plot(d$top_k, panels[[i]], type = "n", xlim = c(-.45, 10.55), ylim = limits,
         axes = FALSE, xlab = "", ylab = "")
    abline(h = ticks, col = gridcol)
    if (i == 2) abline(h = 50, lty = 2, col = muted)
    axis(2, at = ticks, labels = paste0(ticks, "%"), tick = FALSE, cex.axis = .87)
    axis(1, at = d$top_k, tck = -.025, cex.axis = .85)
    lines(d$top_k, panels[[i]], col = teal, lwd = 2)
    points(d$top_k, panels[[i]], pch = 19, col = teal, cex = 1)
    text(d$top_k, panels[[i]], paste0(formatC(panels[[i]], format = "f", digits = 1), "%"),
         pos = 3, offset = .6, cex = .78, xpd = NA)
    title(main = top[i], adj = 0, cex.main = .93, line = .45)
    if (i == 2) mtext("Number of most-cited instruments omitted as destinations", 1, 1.65, cex = .83)
  }
}
draw_files("figure_2_recipients", 7.2, 4.6, target_plot)
cycle_plot <- function() {
  par(mar = c(3.25, 1.1, .6, .8), mgp = c(2, .45, 0))
  plot.new()
  plot.window(c(2100, 6320), c(0, 2.6))
  xt <- seq(2500, 6000, 500)
  abline(v = xt, col = gridcol)
  for (i in seq_len(nrow(cy))) {
    v <- cy[i, ]
    y <- 2.04 - (i - 1) * 1.18
    polygon_y <- density(draw_list[[as.character(v$scenario)]]$cycles, cut = 0)
    ys <- .45 * polygon_y$y / max(polygon_y$y)
    polygon(c(polygon_y$x[1], polygon_y$x, tail(polygon_y$x, 1)), c(y, y + ys, y),
            col = "#A6D3CC", border = NA)
    segments(v$min, y, v$max, y, col = teal, lwd = 1.3)
    segments(v$p025, y, v$p975, y, col = teal, lwd = 4)
    points(v$observed, y, pch = 18, col = rust, cex = 1.3)
    text(v$observed, y + .20, format(v$observed, big.mark = ","), col = rust, font = 2, cex = .88)
    text(2180, y - .23, c("Nominal extraction", "After 14 verified additions")[i], adj = 0, cex = .83)
  }
  axis(1, at = xt, labels = format(xt, big.mark = ",", trim = TRUE), tck = -.02, cex.axis = .78)
  title(xlab = "Repeated configurations of two articles and two cited instruments", cex.lab = .87)
}
draw_files("figure_3_recurrence", 7.2, 3.75, cycle_plot)
