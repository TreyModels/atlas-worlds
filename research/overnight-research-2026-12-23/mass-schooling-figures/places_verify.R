# Run from the directory containing the CSVs, using base R.
inputs <- read.csv("places_country_inputs.csv")
pairs <- read.csv("places_matches.csv")
estimates <- read.csv("places_estimates.csv")
near <- function(x, y) stopifnot(isTRUE(all.equal(as.numeric(x), as.numeric(y), tolerance=1e-7)))
for (group in split(pairs, interaction(pairs$start, pairs$measure, pairs$design, drop=TRUE))) {
    stopifnot(!anyDuplicated(c(group$high, group$low)))
    countries <- subset(inputs, start == group$start[1] & measure == group$measure[1])
    high <- countries[match(group$high, countries$code), ]
    low <- countries[match(group$low, countries$code), ]
    stopifnot(all(high$status == "eligible"), all(low$status == "eligible"))
    for (field in c("primary", "fewer", "lower", "upper", "lower_teachers", "upper_teachers")) {
        near(group[[field]], high[[field]] - low[[field]])
    }
    stopifnot(all(group$fewer >= .30 - 1e-9), all(abs(group$primary) <= 3 + 1e-9))
    if (group$design[1] != "main") next
    stopifnot(all(abs(group$primary0) <= 20), all(abs(group$lower0) <= 20), all(abs(group$upper0) <= 20))
    for (stage in c("lower", "upper")) {
        ref <- subset(estimates, start == group$start[1] & measure == group$measure[1] &
                      design == "main" & resource == "none" & spec == "core")
        ref <- ref[ref$stage == stage, ]
        interval <- t.test(group[[stage]])$conf.int
        near(c(nrow(group), mean(group[[stage]]), interval), c(ref$pairs, ref$estimate, ref$low, ref$high))
    }
}
for (stage in c("lower", "upper")) {
    for (design_name in c("main", paste0(stage, "_staff_available"))) {
        group <- subset(pairs, start == 1980 & design == design_name)
        model <- lm(gain ~ staffing, data=data.frame(gain=group[[stage]], staffing=group[[paste0(stage, "_teachers")]]))
        x <- model.matrix(model)
        score <- x * as.numeric(resid(model) / (1 - hatvalues(model)))
        bread <- solve(crossprod(x))
        variance <- bread %*% crossprod(score) %*% bread
        b <- coef(model)[1]
        delta <- qt(.975, df.residual(model)) * sqrt(variance[1, 1])
        ref <- subset(estimates, start == 1980 & design == design_name & resource == "teachers" & spec == "equal_growth")
        ref <- ref[ref$stage == stage, ]
        near(c(nobs(model), b, b-delta, b+delta), c(ref$pairs, ref$estimate, ref$low, ref$high))
    }
}
cat("Verified all pair memberships and recorded contrasts, eight main estimates and intervals, and four staffing-adjusted estimates and HC3 intervals.\n")
