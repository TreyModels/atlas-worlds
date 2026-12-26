s <- read.csv("../floor_selected.csv")
school <- read.csv("../floor_schooling.csv")
s <- subset(s,rule=="main")
getschool <- function(year,code,stage) {
  v <- school[school$year==year & school$code==code,stage]
  if(length(v)==1) v else NA_real_
}
s$prior <- mapply(function(y,c,k) getschool(y-1,c,k)-getschool(y-4,c,k),s$start,s$code,s$stage)
s$later <- mapply(function(y,c,k) getschool(y+4,c,k)-getschool(y+1,c,k),s$end,s$code,s$stage)
s <- s[complete.cases(s[c("prior","later","worker_change")]),]
stopifnot(!anyDuplicated(s[c("code","stage")]))
out <- list()
for (stage in unique(s$stage)) {
  d <- s[s$stage==stage,]
  for(direction in c("worker_first","school_first")) {
    x <- if(direction=="worker_first") d$worker_change else d$prior
    y <- if(direction=="worker_first") d$later else d$worker_change
    # Exact rank test with no tied ranks. Descriptive inference conditional on selected systems.
    test <- cor.test(x,y,method="spearman",exact=!anyDuplicated(x) && !anyDuplicated(y))
    out[[length(out)+1]] <- data.frame(stage,direction,systems=nrow(d),rho=unname(test$estimate),p=test$p.value)
  }
}
a <- do.call(rbind,out)
a$holm <- p.adjust(a$p,"holm")
write.csv(a,"floor_timing.csv",row.names=FALSE)
write.csv(s[c("code","stage","start","end","prior","worker_change","later")],"floor_timing_systems.csv",row.names=FALSE)
print(a)
