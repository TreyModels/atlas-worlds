d <- read.csv("historical_reach_pairs.csv")
summ <- function(v) {
 n <- length(v);se <- sd(v)/sqrt(n);b <- mean(v);m <- qt(.975,n-1)*se
 c(n=n,mean=b,lo=b-m,hi=b+m,p=2*pt(-abs(b/se),n-1))
}
rows <- list()
for (k in split(d,interaction(d$design,d$stage,drop=TRUE))) {
 stopifnot(!anyDuplicated(c(k$higher,k$lower)))
 rows[[length(rows)+1]] <- data.frame(design=k$design[1],outcome=k$stage[1],t(summ(k$gain_difference)),
  mean_reach_gap=mean(k$reach_gap),mean_school_gap=mean(k$school_gap))
}
w <- reshape(subset(d,design=="common",c("higher","stage","gain_difference")),idvar="higher",timevar="stage",direction="wide")
for(pair in combn(c("pri","sec","ter"),2,simplify=FALSE)){
 v <- w[[paste0("gain_difference.",pair[2])]]-w[[paste0("gain_difference.",pair[1])]]
 rows[[length(rows)+1]] <- data.frame(design="common contrast",outcome=paste(rev(pair),collapse="-"),t(summ(v)),mean_reach_gap=NA,mean_school_gap=NA)
}
r <- do.call(rbind,rows);r$holm <- ave(r$p,r$design=="both_higher",FUN=function(p) p.adjust(p,"holm"));write.csv(r,"historical_reach_summary.csv",row.names=FALSE);print(r)
