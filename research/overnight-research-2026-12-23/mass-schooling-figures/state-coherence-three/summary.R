d <- read.csv("pairs.csv")
r <- do.call(rbind,lapply(split(d,interaction(d$rule,d$stage,drop=TRUE)),function(g) {
 stopifnot(!anyDuplicated(c(g$high,g$low)))
 v <- g$gain_diff;n <- length(v); est <- mean(v)
 margin <- if(n>=3) qt(.975,n-1)*sd(v)/sqrt(n) else NA
 data.frame(rule=g$rule[1],stage=g$stage[1],pairs=n,mean_gap=mean(g$score_gap),
 mean_log_income_gap=mean(g$income_diff),mean_start_gap=mean(g$initial_diff),
 diff=est,lo=est-margin,hi=est+margin,p=if(n>=3)t.test(v)$p.value else NA)
}))
r$holm_12 <- p.adjust(r$p,"holm",n=12)
write.csv(r,"summary.csv",row.names=FALSE);print(r)
