# Verify the main correlations. Check the influence of country and region.
d <- read.csv(gzfile("order_windows.csv.gz"))
r <- read.csv("order_estimates.csv")
partial <- function(z, direction, weight=FALSE) {
  z <- z[ave(z$year,z$code,FUN=length)>=2,]
  if(nrow(z)<20 || length(unique(z$code))<8) return(NA_real_)
  z$w <- if (weight) 1/ave(z$year,z$code,FUN=length) else 1
  z$j0 <- log(z$jobs0)
  x <- if (direction=="school_first") z$school1-z$school0 else log(z$jobs1/z$jobs0)
  y <- if (direction=="school_first") log(z$jobs2/z$jobs1) else z$school2-z$school1
  a <- resid(lm(x~school0+j0+income0+factor(year)+factor(code),data=z,weights=w))
  b <- resid(lm(y~school0+j0+income0+factor(year)+factor(code),data=z,weights=w))
  sum(z$w*a*b)/sqrt(sum(z$w*a*a)*sum(z$w*b*b))
}
for(i in which(r$span==5 & r$spec=="main" & r$job_measure=="headcount")) {
  z <- d[d$span==5 & d$stage==r$stage[i],]
  stopifnot(abs(partial(z,r$direction[i])-r$estimate[i])<1e-7)
}
a <- subset(d,span==5 & stage=="lower")
out <- list()
for (check in c("common","equal_country","omit_ECU","outside_ECA","ECA_only","five_year_grid_0","five_year_grid_1","five_year_grid_2","five_year_grid_3","five_year_grid_4")){
  z <- switch(check,omit_ECU=subset(a,code!="ECU"),outside_ECA=subset(a,region!="Europe & Central Asia"),
              ECA_only=subset(a,region=="Europe & Central Asia"),a)
  if(startsWith(check,"five_year_grid_")) z<-z[z$year%%5==as.integer(sub("five_year_grid_","",check)),]
  z<-z[ave(z$year,z$code,FUN=length)>=2,]
  out[[check]]<-data.frame(check=check,systems=length(unique(z$code)),windows=nrow(z),
                           correlation=partial(z,"school_first",check=="equal_country"))
}
write.csv(do.call(rbind,out),"order_lower_checks.csv",row.names=FALSE)
cat("Verified all eight main correlations.\n")
