# Paper 05. Estimate how the conditional tax slope varies by income and
# initial completion. These are overlapping country histories with selection
# following the earlier search. Cluster by country and preserve the original rows.
library(fixest)
root <- if(file.exists("../diagnostics-dec29/windows.csv.gz")) ".." else "/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH"
w <- read.csv(file.path(root,"diagnostics-dec29/windows.csv.gz"))
a <- subset(w,key=="tax_CR.MOD.2")
stopifnot(!anyDuplicated(a[c("code","year")]))
a <- a[ave(a$year,a$code,FUN=length)>=2,]
cut <- median(a$income,na.rm=TRUE)
a <- subset(a,!is.na(income))
a$high <- as.integer(a$income>=cut)
a <- a[ave(a$year,a$code,a$high,FUN=length)>=2,]
a$x <- a$e1-a$e0
a$y <- a$s2-a$s1
a$prior <- a$s1-a$s0
a$inc <- a$income-cut
a$start <- (a$s0-80)/10
a$group <- interaction(a$code,a$high)
a$calendar <- interaction(a$year,a$high)
stopifnot(nrow(a)==1070,length(unique(a$code))==92)
print(table(a$high))
res <- list()
for(i in 0:1){
 b <- subset(a,high==i)
 m <- feols(y~x+s0+e0+prior|code+year,b,vcov=~code)
 q <- feols(x~s0+e0+prior|code+year,b)
 v <- feols(y~s0+e0+prior|code+year,b)
 print(c(coef(m)[1],cor(resid(q),resid(v))))
}
models <- list(
 split=y~x+x:high+(s0+e0+prior)*high-high|group+calendar,
 income=y~x*inc+s0+e0+prior|code+year,
 completion=y~x*start+e0+prior|code+year,
 both=y~x*inc+x*start+e0+prior|code+year,
 both_flexible=y~x*inc+x*start+e0+prior+I(start^2)+I(inc^2)|code+year,
 both_group=y~x+x:high+(s0+e0+prior)*high-high+x:start|group+calendar)
models$earlier <- prior~x*inc+x*start+e0|code+year
models$year_income <- y~x*inc+x*start+e0+prior|code+year[inc]
models$country_trend <- y~x*inc+x*start+e0+prior|code[year]+year
a$initial <- ave(a$income,a$code,FUN=function(x)x[1])-cut
models$initial_income <- y~x+x:initial+x*start+e0+prior|code+year
for(k in names(models)){
 m <- feols(models[[k]],a,vcov=~code)
 ci <- confint(m)
 ct <- coeftable(m)
 res[[k]] <- data.frame(model=k,term=rownames(ct),estimate=ct[,1],lo=ci[,1],hi=ci[,2],p=ct[,4],n=nobs(m))
}
results <- do.call(rbind,res)
write.csv(results,'fiscal.csv',row.names=FALSE)
print(subset(results,grepl('x:',term)),row.names=FALSE)
loo <- sapply(unique(a$code),function(k)coef(feols(models$both,subset(a,code!=k),vcov=~code))["x:inc"])
print(range(loo))
write.csv(data.frame(code=unique(a$code),estimate=loo),"fiscal-leave-one.csv",row.names=FALSE)
