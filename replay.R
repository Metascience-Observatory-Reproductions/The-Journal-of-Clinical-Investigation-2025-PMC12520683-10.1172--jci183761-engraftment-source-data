# Regenerate the 'Figure 3K' rows of the Supporting data values workbook in base R, without Python.
#
# The paper says its statistics were run in R 4.2.2 and GraphPad Prism. Ordinary R code
# (set.seed(1); rnorm(...)) does not give these values: the stream is NumPy's legacy
# RandomState. This script imitates it step by step (the same approach as replay.py):
#   1. np.random.seed(s) = init_genrand(s) on the Mersenne Twister; R's set.seed() scrambles the
#      seed first, so the state is computed here and written into .Random.seed.
#   2. NumPy's random_sample() joins two 32-bit outputs into a 53-bit double (u53 below).
#   3. NumPy's legacy normal() is the polar Box-Muller method with a cached second value.
#
# Run:  Rscript replay.R     (base R only; exits non-zero unless all 120 cells reproduce)

d <- read.csv("figure_3K.csv", colClasses = "character")
fields <- paste0(rep(c("WT", "HET", "KO"), each = 5), "_", rep(1:5, 3))

mul32 <- function(a, x) {
  ah <- a %/% 65536; al <- a %% 65536
  ((al * x) %% 2^32 + ((ah * x) %% 65536) * 65536) %% 2^32
}
init_genrand <- function(s) {
  mt <- numeric(624); mt[1] <- s
  for (i in 2:624) {
    x <- mt[i - 1]
    x <- x - x %% 4 + bitwXor(as.integer(x %% 4), as.integer(x %/% 2^30))
    mt[i] <- (mul32(1812433253, x) + (i - 1)) %% 2^32
  }
  mt
}
seed_numpy <- function(s) {
  RNGkind("Mersenne-Twister", "Inversion", "Rejection")
  set.seed(1)
  mt <- init_genrand(s)
  .Random.seed <<- c(.Random.seed[1], 624L, as.integer(ifelse(mt >= 2^31, mt - 2^32, mt)))
  cache <<- NULL
}
u53 <- function(n) {
  y <- round(runif(2 * n) * 2^32)
  a <- y[c(TRUE, FALSE)] %/% 32; b <- y[c(FALSE, TRUE)] %/% 64
  (a * 67108864 + b) / 9007199254740992
}
cache <- NULL
gauss <- function() {
  if (!is.null(cache)) { g <- cache; cache <<- NULL; return(g) }
  repeat {
    x1 <- 2 * u53(1) - 1; x2 <- 2 * u53(1) - 1
    r2 <- x1 * x1 + x2 * x2
    if (r2 < 1 && r2 != 0) break
  }
  f <- sqrt(-2 * log(r2) / r2)
  cache <<- f * x1
  f * x2
}
np_normal <- function(mean, sd, n) mean + sd * vapply(seq_len(n), function(i) gauss(), 0)

# table, week, seed, mean, sd, draws to skip first (same recipe as replay.py)
recipe <- list(
  list("All CD45.2 cells",  4, 1, 25, 2.0), list("All CD45.2 cells", 16, 1, 32, 3.0),
  list("All CD45.2 cells", 12, 1, 40, 4.0), list("All CD45.2 cells",  8, 1, 38, 5.0),
  list("Myeloid cells",     4, 42, 16, 4.0), list("Myeloid cells",     8, 42, 22, 2.0),
  list("Myeloid cells",    16, 42, 29, 1.5), list("Myeloid cells",    12, 42, 31, 2.5))
ok <- 0; n <- 0; gen <- list()
for (seed in c(1, 42)) {
  seed_numpy(seed)
  for (r in recipe) if (r[[3]] == seed) gen[[paste(r[[1]], r[[2]])]] <- np_normal(r[[4]], r[[5]], 15)
}
seed_numpy(42); invisible(np_normal(0, 1, 15))          # skip positions 0-14
gen[["CD8 T cells 8"]] <- np_normal(10, 4, 15)

for (key in names(gen)) {
  if (key == "Myeloid cells 16") next                    # not claimed (11 of 15 match; see README)
  tab <- sub(" [0-9]+$", "", key); wk <- sub("^.* ", "", key)
  row <- d[d$table == tab & d$week == wk, ]
  pub <- as.numeric(unlist(row[fields]))
  hit <- round(gen[[key]], 1) == pub
  cat(sprintf("%s, week %s: %d of 15 cells reproduced\n", tab, wk, sum(hit)))
  ok <- ok + sum(hit); n <- n + 15
}
cat(sprintf("\n%d of %d claimed cells reproduced.\n", ok, n))
if (ok != n) quit(status = 1)
