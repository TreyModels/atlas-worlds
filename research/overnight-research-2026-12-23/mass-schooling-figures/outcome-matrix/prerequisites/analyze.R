load("~/overnight-research-local/entry-duration/past_epop.rda")
ages <- paste0(seq(25,60,5),"--",seq(29,64,5))
edu <- c("No Education","Incomplete Primary","Primary","Lower Secondary","Upper Secondary","Post Secondary")
d <- subset(past_epop,age %in% ages & education %in% edu)
stopifnot(!anyDuplicated(d[c("country_code","year","age","sex","education")]))
d$lower <- d$epop*(d$education %in% edu[4:6])
d$upper <- d$epop*(d$education %in% edu[5:6])
d$n <- is.finite(d$epop)
s <- aggregate(d[c("epop","lower","upper","n")],d[c("country_code","year")],sum)
s <- subset(s,n==96 & epop>0)
iso <- read.csv("../../entry-validation/universe.csv")
s <- merge(s,iso[c("country_code","code")],by="country_code")
stage <- function(name,v) data.frame(stage=name,code=s$code,year=s$year,pct=100*v/s$epop)
stocks <- rbind(stage("lower",s$lower),stage("upper",s$upper))
b <- read.csv("~/overnight-research-local/comparative-transitions-dec26/BL2013_MF_v2.2.csv")
b <- subset(b,agefrom %in% seq(25,60,5) & ageto==agefrom+4 & sex=="MF" & is.finite(lhc) & is.finite(pop))
stopifnot(!anyDuplicated(b[c("WBcode","year","agefrom")]))
b$num <- b$lhc*b$pop
b$n <- 1
b <- aggregate(b[c("num","pop","n")],b[c("WBcode","year")],sum)
b <- subset(b,n==8 & pop>0)
stocks <- rbind(stocks,data.frame(stage="tertiary",code=b$WBcode,year=b$year,pct=b$num/b$pop))
e <- read.csv("~/massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv")
e <- subset(e,in_rankings=="True" & is.finite(eci_sitc))
key <- function(c,y) paste(c,y)
rows <- list()
for(k in unique(stocks$stage)){
 a <- subset(stocks,stage==k)
 for(h in c(10,15,20)){
  z <- subset(a,year>=1995 & year+h<=max(e$year))
  at <- function(offset) e$eci_sitc[match(key(z$code,z$year+offset),key(e$country_iso3_code,e$year))]
  z$h <- h;z$base <- at(0);z$gain <- at(h)-z$base
  z$min_final3_gain <- pmin(at(h),at(h-1),at(h-2))-z$base
  z$max_school <- do.call(pmax,lapply(seq(0,h,5),function(i) a$pct[match(key(z$code,z$year+i),key(a$code,a$year))]))
  rows[[length(rows)+1]] <- subset(z,is.finite(gain))
 }
}
w <- do.call(rbind,rows)
write.csv(w,"windows.csv",row.names=FALSE)
sums <- list()
for(k in unique(w$stage)) for(h in c(10,15,20)) for(cut in c(1,5,10,25,50,90)) for(rule in c("start","throughout")){
 a <- w[w$stage==k & w$h==h,]
 share <- if(rule=="start") a$pct else a$max_school
 for(side in c("below","at_or_above")){
  a1 <- a[is.finite(share) & if(side=="below") share<cut else share>=cut,]
  strict <- subset(a1,is.finite(min_final3_gain))
  count <- function(x) length(unique(x$code))
  sums[[length(sums)+1]] <- data.frame(stage=k,horizon=h,cut,rule,side,windows=nrow(a1),systems=count(a1),positive=sum(a1$gain>0),positive_systems=count(subset(a1,gain>0)),strict_windows=nrow(strict),strict_systems=count(strict),sustained=sum(strict$min_final3_gain>=.2),sustained_systems=count(subset(strict,min_final3_gain>=.2)))
 }
}
write.csv(do.call(rbind,sums),"thresholds.csv",row.names=FALSE)
