# Independent replay of headline country/year slopes from the exported windows.
windows <- read.csv(gzfile("modern_windows.csv.gz"))
est <- read.csv("modern_estimates.csv")
sel <- subset(est, phase=="all" & country_fe=="True" & h==5 &
    ((measure=="prior_wage_gap_change" & outcome %in% c("hh_upper","hh_tertiary","tertiary_ger")) |
     (measure=="firms_constraint" & outcome=="upper_ger") |
     (measure=="prior_spending_growth_all" & outcome=="tax_share")))
for (i in seq_len(nrow(sel))) {
    r <- sel[i,]
    g <- subset(windows, measure==r$measure & outcome==r$outcome & h==5 & future==r$future)
    repeat {
        n <- nrow(g)
        g <- subset(g, ave(year,year,FUN=length)>=2)
        g <- subset(g, ave(year,code,FUN=length)>=2)
        if(nrow(g)==n) break
    }
    m <- lm(y~x+baseline+y_pre+income+factor(year)+factor(code), data=g)
    stopifnot(nrow(g)==r$windows,abs(coef(m)["x"]-r$slope)<1e-6)
}
stopifnot(nrow(sel)==7)
cat("Verified seven independent slopes and their window counts.\n")
