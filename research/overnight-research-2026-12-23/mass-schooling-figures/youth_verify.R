# Independent checks of published slopes, their timing identity and youth standard errors.
endpoint <- read.csv("endpoint_windows.csv.gz")
results <- read.csv("endpoint_results.csv")
for (s in unique(endpoint$signal)) {
  d <- subset(endpoint, signal == s)
  controls <- c("public_initial","private_initial","agegain",
                if (s == "intake") "feeder_initial" else "teachers_initial",
                "factor(code)","factor(year)")
  residual <- function(var) resid(lm(reformulate(controls,var),data=d))
  x <- residual("x")
  extract <- function(label, field)
    results[results$signal == s & results$sample == "common" & results$test == label,field]
  for (entry in list(c("adj","adjacent"),c("gap","separated"),c("difference","paired_slope_difference"))) {
    y <- residual(entry[1])
    stopifnot(abs(sum(x*y)/sum(x^2) - extract(entry[2],"slope")) < 1e-7)
    stopifnot(abs(cor(x,y) - extract(entry[2],"r")) < 1e-7)
  }
  stopifnot(max(abs(d$adj-d$gap-d$first+d$last)) < 1e-8)
}
youth <- read.csv("youth_windows.csv.gz")
yr <- read.csv("youth_results.csv")
for (i in which(yr$gap == 0 & yr$spec == "stage_age" & is.finite(yr$holm_main))) {
  d <- subset(youth, level == yr$level[i] & metric == yr$metric[i] & spec == "stage_age")
  fit <- lm(y ~ x + y0 + pop0 + factor(code) + factor(year), data=d)
  x <- resid(lm(x ~ y0 + pop0 + factor(code) + factor(year), data=d))
  scores <- tapply(x*resid(fit)/sum(x*x), d$code, sum)
  g <- length(scores)
  se <- sqrt(sum(scores^2)*g/(g-1)*(nrow(d)-1)/df.residual(fit))
  beta <- unname(coef(fit)["x"])
  stopifnot(abs(beta-yr$slope[i]) < 1e-6,
            abs(beta-qt(.975,g-1)*se-yr$low[i]) < 1e-6)
}
sel <- yr$gap == 0 & yr$spec == "stage_age" & is.finite(yr$holm_main)
stopifnot(sum(sel) == 12, max(abs(p.adjust(yr$p[sel],"holm")-yr$holm_main[sel])) < 1e-7)
cat("Both timing contrasts and all 12 main youth estimates, clustered intervals and Holm corrections agree.\n")
