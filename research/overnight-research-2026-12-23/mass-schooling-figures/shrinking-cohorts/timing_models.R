# Compare forward and reverse partial correlations on the same country-years.
w <- read.csv("windows.csv")
results <- list()
joint <- merge(subset(w,driver=="teachers",c(code,year)),
               subset(w,driver=="lower_roll",c(code,year)), by=c("code","year"))
for (sample in c("available","same_teacher_and_lower_records","omit_2012_2013_transition")) {
for (driver in unique(w$driver)) {
  if (sample != "available" && !driver %in% c("teachers","lower_roll")) next
  d <- w[w$driver == driver,]
  if (sample == "omit_2012_2013_transition") d <- d[d$year+4 < 2012 | d$year-3 > 2013,]
  if (sample == "same_teacher_and_lower_records") d <- merge(d,joint,by=c("code","year"))
  d <- d[ave(d$year, d$code, FUN=length) >= 2,]
  if (length(unique(d$code)) < 8) next
  for (own_history in c(FALSE,TRUE)) {
    model <- function(x, y, past) {
      controls <- c("factor(code)", "factor(year)", "age_gain", if (own_history) past)
      u <- resid(lm(reformulate(controls,x),d))
      v <- resid(lm(reformulate(controls,y),d))
      if (sd(u)<1e-5 || sd(v)<1e-5) stop("Degenerate series")
      a <- u/sqrt(sum(u^2))
      b <- v/sqrt(sum(v^2))
      r <- sum(a*b)
      score <- tapply(a*b-r*(a*a+b*b)/2,d$code,sum)
      fit <- lm(reformulate(c(x,controls),y),d)
      g <- length(score)
      adjustment <- sqrt(g/(g-1)*(nrow(d)-1)/df.residual(fit))
      list(r=r, score=score*adjustment)
    }
    f <- model("early","later_pupils","early_pupils")
    b <- model("early_pupils","later","early")
    report <- function(label,r,score) {
      half <- qt(.975,length(score)-1)*sqrt(sum(score^2))
      data.frame(sample,driver,own_history,direction=label,countries=length(score),windows=nrow(d),
                 correlation=r,low=r-half,high=r+half)
    }
    results <- c(results,list(report("driver then pupils",f$r,f$score),
                          report("pupils then driver",b$r,b$score),
                          report("paired difference",f$r-b$r,f$score-b$score)))
  }
}
}
out <- do.call(rbind,results)
out$p <- 2*pt(-abs(out$correlation/((out$high-out$low)/(2*qt(.975,out$countries-1)))),out$countries-1)
out$holm <- NA_real_
for (prior in c(FALSE,TRUE)) {
  idx <- out$sample == "available" & out$direction == "paired difference" & out$own_history == prior
  out$holm[idx] <- p.adjust(out$p[idx], method="holm")
}
write.csv(out,"timing_models.csv",row.names=FALSE)
