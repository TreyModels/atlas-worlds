# Disjoint pairs chosen on secondary expansion. Test signs of within-pair contrasts.
out <- list()
for (sample in c("school_year","strict")) {
  d <- read.csv(paste0("../../astra-review/bundle/pairs_",sample,".csv"))
  stopifnot(!anyDuplicated(c(d$rise_code,d$stall_code)))
  for (measure in c("electricity","dtp3","urban","gdppc")) for (period in c("base","pre","change","post")) {
    suffix <- paste(measure,period,sep="_")
    diff <- d[[paste0("rise_",suffix)]]-d[[paste0("stall_",suffix)]]
    diff <- diff[is.finite(diff)]
    nz <- diff[diff!=0]
    out[[length(out)+1]] <- data.frame(sample,measure,period,n=length(diff),positive=sum(diff>0),
      ties=sum(diff==0),median_difference=median(diff),p=if(length(nz)) binom.test(sum(nz>0),length(nz))$p.value else 1)
  }
}
r <- do.call(rbind,out)
r$holm <- p.adjust(r$p,"holm")
write.csv(r,"paired.csv",row.names=FALSE)
print(subset(r,sample=="school_year" & period %in% c("base","change")))
