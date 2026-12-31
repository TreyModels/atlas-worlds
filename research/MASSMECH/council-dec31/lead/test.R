# Association between staff growth during a pause and subsequent growth.
# Overlapping windows and common year shocks. The exposure is not assigned.
library(clubSandwich)
out <- if (file.exists('capacity.csv')) '.' else 'council-rounds/lead'
d <- read.csv(file.path(out,'capacity.csv'))
d$grow <- as.integer(d$growth=='True')
d$clean <- d$clean=='True'
d$year <- factor(d$year)
d$code <- factor(d$code)
d$start <- d$start/10
d$baseline_staff <- log(d$baseline_staff)
base <- c('start','base_income','baseline_staff','age_change','roll_change','prior_age','prior_roll','prior_staff')
res <- list()
support <- list()
samples <- list()
leave <- list()
fit <- function(a,stage,kind,y,controls=base,within=FALSE,dropone=FALSE){
  b <- a[complete.cases(a[,c(y,controls)]),]
  b <- droplevels(b)
  if(!nrow(b))return(NULL)
  b <- b[ave(b$grow,b$year,FUN=function(x)length(unique(x)))==2,]
  if(within)b <- b[ave(b$grow,b$code,FUN=function(x)length(unique(x)))==2,]
  b <- droplevels(b)
  n <- length(unique(b$code))
  n1 <- length(unique(b$code[b$grow==1]))
  n0 <- length(unique(b$code[b$grow==0]))
  key <- paste(stage,kind,y,sep='/')
  support[[key]] <<- data.frame(stage,kind,y,n,n1,n0,windows=nrow(b))
  if(min(n1,n0)<10)return(NULL)
  b$weight <- 1/ave(b$grow,b$code,FUN=length)
  f <- reformulate(c('grow','year',controls,if(within)'code'),response=y)
  m <- lm(f,data=b,weights=weight)
  if(anyNA(coef(m)))return(NULL)
  cr <- coef_test(m,vcov='CR2',cluster=b$code,inverse_var=FALSE)
  r <- cr[rownames(cr)=='grow',]
  q <- qt(.975,r$df_Satt)
  res[[key]] <<- data.frame(stage,kind,y,n,n1,n0,windows=nrow(b),estimate=r$beta,lo=r$beta-q*r$SE,hi=r$beta+q*r$SE,p=r$p_Satt,df=r$df_Satt)
  samples[[key]] <<- data.frame(stage,kind,y,code=b$code,year=b$year)
  if(dropone){
    values <- sapply(levels(b$code),function(k)coef(lm(f,data=b[b$code!=k,],weights=weight))['grow'])
    leave[[key]] <<- data.frame(stage,kind,y,omitted=levels(b$code),estimate=values)
  }
}
for(st in unique(d$stage)){
 z <- subset(d,stage==st & !is.na(early_excess))
 z$later_up <- 100*(z$later_roll>0)
 z$prior_up <- 100*(z$prior_roll>0)
 z$early_up <- 100*(z$early_roll>0)
 for(k in c('later_excess','later_ger','later_roll','later_age','later_up')){
   fit(z,st,'calendar',k,character(0))
   fit(z,st,'adjusted',k,dropone=k=='later_excess')
 }
 for(k in c('early_excess','prior_excess','early_up','prior_up'))fit(z,st,'earlier',k,c('start','base_income','baseline_staff','age_change','roll_change'))
 fit(z,st,'within','later_excess',within=TRUE)
 fit(subset(z,roll_change>=100*log(1.02)),st,'pupils growing','later_excess')
 fit(subset(z,clean),st,'unflagged','later_excess')
 for(th in c(0,5)){
    v <- z
    v$grow <- as.integer(v$staff_change>=100*log(1+th/100))
    fit(v,st,paste('staff threshold',th),'later_excess')
 }
 z <- subset(z,!is.na(lead_excess))
 fit(z,st,'same dates','later_excess')
 fit(z,st,'disjoint','lead_excess')
}
a <- do.call(rbind,res)
a$holm <- p.adjust(a$p,method='holm')
write.csv(a,file.path(out,'results.csv'),row.names=FALSE)
write.csv(do.call(rbind,support),file.path(out,'support.csv'),row.names=FALSE)
write.csv(do.call(rbind,leave),file.path(out,'leave.csv'),row.names=FALSE)
write.csv(do.call(rbind,samples),gzfile(file.path(out,'windows.csv.gz')),row.names=FALSE)
print(a[a$kind=='adjusted' & a$y=='later_excess',c('stage','n','estimate','lo','hi','p','holm')])
print(a[a$holm<.05,c('stage','kind','y','n','estimate','holm')])
print(nrow(a))
