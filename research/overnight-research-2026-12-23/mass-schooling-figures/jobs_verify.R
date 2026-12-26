# Recompute all paired means and t intervals from the published national inputs.
d <- read.csv("jobs_country_inputs.csv")
p <- read.csv("jobs_pairs.csv")
est <- read.csv("jobs_results.csv")
for (group in split(p, interaction(p$start,p$market,drop=TRUE))) {
    s <- subset(d, start==group$start[1] & market==group$market[1])
    h <- s[match(group$high,s$code),]
    l <- s[match(group$low,s$code),]
    stopifnot(!anyDuplicated(c(h$code,l$code)),all(abs(h$primary_gain-l$primary_gain)<=3+1e-8),
              all((h$jobs1-h$jobs0)-(l$jobs1-l$jobs0)>=3-1e-8))
    for(st in c("lower","upper")){
        y <- (h[[paste0(st,"2")]]-h[[paste0(st,"1")]])-(l[[paste0(st,"2")]]-l[[paste0(st,"1")]])
        stopifnot(max(abs(y-group[[st]]))<1e-7)
        r <- subset(est,start==group$start[1] & market==group$market[1] & stage==st & spec=="main")
        stopifnot(max(abs(c(mean(y),t.test(y)$conf.int)-c(r$estimate,r$low,r$high)))<1e-6)
    }
}
cat("Main results verified against country inputs.\n")
