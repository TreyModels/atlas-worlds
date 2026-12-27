# Run from this directory. WIC population is in thousands.
load("~/overnight-research-local/entry-duration/past_epop.rda")
ages <- paste0(seq(25,60,5),"--",seq(29,64,5))
levels6 <- c("No Education","Incomplete Primary","Primary","Lower Secondary","Upper Secondary","Post Secondary")
d <- subset(past_epop,age %in% ages & education %in% levels6)
stopifnot(!anyDuplicated(d[c("country_code","year","age","sex","education")]))
d$complete <- is.finite(d$epop)
d$primary <- d$epop*(d$education %in% levels6[3:6])
d$secondary <- d$epop*(d$education %in% levels6[5:6])
d$postsecondary <- d$epop*(d$education=="Post Secondary")
s <- aggregate(d[c("epop","primary","secondary","postsecondary","complete")],d[c("country_code","year")],sum)
s <- subset(s,complete==96 & epop>0)
iso <- read.csv("../entry-validation/universe.csv")
s <- merge(s,iso[c("country_code","code")],by="country_code")
write.csv(s,"workforce_thousands.csv",row.names=FALSE)
eci <- read.csv("~/massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv")
eci <- subset(eci,in_rankings=="True" & is.finite(eci_sitc))
key <- function(code,year) paste(code,year)
look <- function(tab,col,code,year) tab[[col]][match(key(code,year),key(tab$code,tab$year))]
eci$code <- eci$country_iso3_code
results <- list()
for(stage in c("primary","secondary","postsecondary")){
 s$share <- 100*s[[stage]]/s$epop
 for(h in c(10,15,20,25)){
  z <- s
  z$eci <- look(eci,"eci_sitc",z$code,z$year)
  z$priorE <- z$eci-look(eci,"eci_sitc",z$code,z$year-5)
  z$priorS <- z$share-look(s,"share",z$code,z$year-5)
  z$futureE <- look(eci,"eci_sitc",z$code,z$year+h)-z$eci
  z$futureS <- look(s,"share",z$code,z$year+h)-z$share
  for(direction in c("schooling_first","complexity_first")){
   forward <- direction=="schooling_first"
   z$x <- if(forward) z$priorS/10 else z$priorE
   z$y <- if(forward) z$futureE else z$futureS
   z$prior <- if(forward) z$priorE else z$priorS
   a <- z[complete.cases(z[c("x","y","eci","share","prior")]),]
   # Remove starting levels, prior outcome trend, population size, system and origin-year effects.
   controls <- ~ eci + share + prior + log(epop) + factor(code) + factor(year)
   if(length(unique(a$year))<2 || !any(table(a$code)>1)){
    results[[length(results)+1]] <- data.frame(stage,h,direction,n=nrow(a),G=length(unique(a$code)),b=NA,se=NA,lo=NA,hi=NA,p=NA)
    next
   }
   X <- model.matrix(controls,a)
   qrX <- qr(X)
   x <- qr.resid(qrX,a$x)
   y <- qr.resid(qrX,a$y)
   b <- sum(x*y)/sum(x*x)
   G <- length(unique(a$code))
   n <- nrow(a)
   scores <- tapply(x*(y-b*x),a$code,sum)
   se <- sqrt(sum(scores^2)*G/(G-1)*(n-1)/(n-qrX$rank-1))/sum(x*x)
   results[[length(results)+1]] <- data.frame(stage,h,direction,n,G,b,se,
      lo=b-qt(.975,G-1)*se,hi=b+qt(.975,G-1)*se,p=2*pt(-abs(b/se),G-1))
  }
 }
}
r <- do.call(rbind,results)
r$holm <- p.adjust(r$p,"holm",n=24)
write.csv(r,"workforce_eci.csv",row.names=FALSE)

# Supplemental between-country comparison. Use the earliest origin with broad ECI coverage.
# Keep 1995 fixed for both horizons. There is no earlier ECI trend in this extract.
cross <- list()
for(stage in c("primary","secondary","postsecondary")){
 s$share <- 100*s[[stage]]/s$epop
 a <- subset(s,year==1995)
 a$x <- (a$share-look(s,"share",a$code,1990))/10
 a$base <- look(eci,"eci_sitc",a$code,1995)
 for(h in c(20,25)){
  a$y <- look(eci,"eci_sitc",a$code,1995+h)-a$base
  fit <- lm(y~x+share+base+log(epop),a)
  X <- model.matrix(fit)
  bread <- solve(crossprod(X))
  V <- bread %*% crossprod(X*(resid(fit)/(1-hatvalues(fit)))) %*% bread
  b <- coef(fit)[["x"]]
  se <- sqrt(V["x","x"])
  cross[[length(cross)+1]] <- data.frame(stage,h,n=nobs(fit),b,se,lo=b-qt(.975,df.residual(fit))*se,hi=b+qt(.975,df.residual(fit))*se,p=2*pt(-abs(b/se),df.residual(fit)))
 }
}
cr <- do.call(rbind,cross)
cr$holm <- p.adjust(cr$p,"holm")
write.csv(cr,"between_country_eci.csv",row.names=FALSE)
