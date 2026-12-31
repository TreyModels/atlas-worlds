# Within-country change in prior five-year exposures and subsequent completion gains.
# Common year effects and clustered uncertainty address overlapping periods.
# The estimates are predictive associations with possible confounding and feedback.
library(fixest)
root <- if(file.exists("econ.csv.gz")) "." else "../did-economy"
cohort <- if(root==".") "divergence" else "../did-divergence"
results <- if(root==".") "prediction" else "."
ids <- read.csv(file.path(cohort,"countries.csv"))$code
d <- read.csv(file.path(root,"econ.csv.gz"))
d <- subset(d,code %in% ids & year>=1998 & year<=2018)
d <- d[order(d$code,d$year),]
stopifnot(nrow(d)==1176,!anyDuplicated(d[c("code","year")]))
d$paid <- d$wage_jobs_est_per_working_age
d$admin_rate <- ifelse(d$public_admin_jobs>0,d$public_admin_jobs/d$jobs*d$employment_rate*10,NA)
e <- read.csv(file.path(results,"estimates.csv"))
e <- subset(e,horizon==5 & mode=="main" & exposure %in% c("electricity","admin_rate","paid"))
for(i in seq_len(nrow(e))){
  a <- d[[e$exposure[i]]]
  b <- d[[paste0(e$stage[i],"_completion")]]
  x <- (a-c(rep(NA,5),head(a,-5)))/10
  y <- c(tail(b,-5),rep(NA,5))-b
  v <- data.frame(code=d$code,year=d$year,x=x,y=y)
  v <- subset(v,year>=2003 & year<=2013 & !is.na(x) & !is.na(y))
  v <- v[ave(v$x,v$code,FUN=length)>=2,]
  m <- feols(y~x|code+year,v,vcov=~code)
  stopifnot(nobs(m)==e$windows[i],abs(coef(m)[1]-e$estimate[i])<1e-7)
}
cat("All nine primary estimates verified in fixest.\n")
