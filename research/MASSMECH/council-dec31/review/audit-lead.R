# Independent review of calendar signals and changes in gaps.
library(clubSandwich)
args <- commandArgs(trailingOnly=TRUE)
root <- if(length(args)) args[1] else '../lead'
d <- read.csv(file.path(root,'capacity.csv'))
d$grow <- as.integer(d$growth=='True')
d$up <- 100*(d$later_roll>0)
d$prior_up <- 100*(d$prior_roll>0)
d$early_up <- 100*(d$early_roll>0)
d$baseline_staff <- log(d$baseline_staff)
d$year <- factor(d$year)
d$code <- factor(d$code)
d$start <- d$start/10
d <- subset(d,!is.na(early_excess))
main <- c('start','base_income','baseline_staff','age_change','roll_change','prior_age','prior_roll','prior_staff')
prior <- c('start','base_income','baseline_staff','prior_age','prior_roll','prior_staff')
results <- list()
for(st in c('primary','tertiary')){
  q <- subset(d,stage==st)
  q <- q[ave(q$grow,q$year,FUN=function(x)length(unique(x)))==2,]
  q <- droplevels(q)
  if(st=='primary'){
    q$pre <- q$prior_age
    q$early <- q$early_age
    q$later <- q$later_age
  } else {
    q$pre <- q$prior_up
    q$early <- q$early_up
    q$later <- q$up
  }
  q$did <- q$later-q$pre
  q$placebo <- q$pre-q$early
  for(kind in c('calendar','country_weight','prior_only','adjusted')){
    terms <- switch(kind,calendar=NULL,country_weight=NULL,prior_only=prior,adjusted=main)
    q$weight <- if(kind=='country_weight')1/ave(q$grow,q$code,FUN=length) else 1/ave(q$grow,q$code,q$grow,FUN=length)
    for(y in if(kind %in% c('calendar','country_weight'))c('early','pre','later','placebo','did') else c('later','did')){
      m <- lm(reformulate(c('grow','year',terms),y),q,weights=weight)
      v <- coef_test(m,vcov='CR2',cluster=q$code,inverse_var=FALSE)
      b <- v$beta[2];se <- v$SE[2];df <- v$df_Satt[2]
      results[[paste(st,kind,y)]] <- data.frame(stage=st,weight=kind,outcome=y,systems=length(unique(q$code)),windows=nrow(q),estimate=b,lo=b-qt(.975,df)*se,hi=b+qt(.975,df)*se,p=v$p_Satt[2])
    }
  }
}
r <- do.call(rbind,results)
r$holm <- p.adjust(r$p,method='holm')
write.csv(r,'audit.csv',row.names=FALSE)
print(round(r[,c('estimate','lo','hi','p','holm')],3))
