# Wage commitments under revenue pressure. These are comparisons of reported
# spending changes, not an experiment or a count of individual appointments.
library(clubSandwich)
a <- read.csv('annual.csv')
stopifnot(!anyDuplicated(a[c('code','year')]))
a <- subset(a,code!='STP')
a$valid <- with(a,b_wages_educ>0 & b_wages_educ<b_educ & b_wages_health>0 & b_wages_health<b_health &
                deflator_wdi>0 & tax_share>0 & is.finite(gdp_pc) & is.finite(population))
a$valid[is.na(a$valid)] <- FALSE
a$receipts <- 100*log(a$tax_share/100)+a$gdp_pc
a$receipts_total <- a$receipts+a$population
a$price <- 100*log(a$deflator_wdi)
a$alternative <- 100*log(a$gdp_current_lcu_wdi/a$gdp_constant_lcu_wdi)
real <- function(v)100*log(ifelse(v>0,v,NA))-a$price-a$population
a$wage <- real(a$b_wages_educ)
a$nonwage <- real(a$b_educ-a$b_wages_educ)
a$health <- real(a$b_wages_health)
a$education <- real(a$b_educ)
a$budget <- real(a$b_total_expend)
a$share <- 100*a$b_wages_educ/a$b_educ
a$rel_nonwage <- a$wage-a$nonwage
a$rel_health <- a$wage-a$health
a$total_wage <- a$wage+a$population
a$wage_implicit <- a$wage+a$price-a$alternative
a$health_share <- 100*a$b_wages_health/a$b_health
for(st in c('primary','lower','upper')){
  a[[paste0(st,'_density')]] <- a[[paste0(st,'_teachers')]]-a[[paste0(st,'_age')]]
}
at <- function(k,j)a[[k]][match(paste(a$code,a$year+j),paste(a$code,a$year))]
base <- a[c('code','year')]
keep <- Reduce('&',lapply(-3:1,function(j)at('valid',j)%in%TRUE))
fields <- c('wage','nonwage','education','health','share','rel_health','rel_nonwage','budget','total_wage','wage_implicit','health_share','receipts','receipts_total','tax_share','gdp_pc','population',paste0(rep(c('primary','lower','upper'),each=4),c('_teachers','_density','_pupils','_age')))
for(k in fields){
  base[[paste0(k,'_start')]] <- at(k,-1)
  for(j in -2:1)base[[paste0(k,c('_early','_prior','_during','_later')[j+3])]] <- at(k,j)-at(k,j-1)
  base[[paste0(k,'_cumulative')]] <- at(k,1)-at(k,-1)
}
z <- base[keep,]
z$wage_contribution <- z$share_start*expm1(z$wage_during/100)
z$other_contribution <- (100-z$share_start)*expm1(z$nonwage_during/100)
stopifnot(max(abs(z$wage_contribution+z$other_contribution-100*expm1(z$education_during/100)))<1e-6)
compare <- function(d,k){
  v <- d[[paste0(k,'_during')]]
  d$fall <- ifelse(v< -5,1,ifelse(abs(v)<=2,0,NA))
  d <- d[!is.na(d$fall),]
  d[ave(d$fall,d$year,FUN=function(x)length(unique(x)))==2,]
}
treat <- compare(z,'receipts')
treat$weight <- 1/ave(treat$fall,treat$code,FUN=length)
write.csv(treat,'windows.csv',row.names=FALSE)
results <- list()
support <- list()
cases <- list()
calc <- function(d,label,keys,controls=character(),modes=c('early','prior','during','later','cumulative','placebo','change','postchange')){
  d <- d[ave(d$fall,d$year,FUN=function(x)length(unique(x)))==2,]
  d$weight <- 1/ave(d$fall,d$code,FUN=length)
  n <- sapply(0:1,function(j)length(unique(d$code[d$fall==j])))
  support[[label]] <<- data.frame(sample=label,windows=nrow(d),countries=length(unique(d$code)),fall=sum(d$fall),controls=sum(1-d$fall),fall_systems=n[2],control_systems=n[1])
  if(!nrow(d))return()
  for(k in keys){
    for(j in modes){
      y <- switch(j,placebo=d[[paste0(k,'_prior')]]-d[[paste0(k,'_early')]],
            change=d[[paste0(k,'_during')]]-d[[paste0(k,'_prior')]],
            postchange=d[[paste0(k,'_later')]]-d[[paste0(k,'_prior')]],d[[paste0(k,'_',j)]])
      d$y <- y
      key <- paste(label,k,j)
      m <- lm(reformulate(c('fall',if(length(unique(d$year))>1)'factor(year)',controls),'y'),d,weights=weight)
      coef <- unname(coef(m)['fall'])
      row <- data.frame(sample=label,outcome=k,period=j,n=nrow(d),countries=length(unique(d$code)),estimate=coef,lo=NA,hi=NA,p=NA,df=NA)
      if(min(n)>=10 && is.finite(coef) && m$df.residual>2){
        cr <- coef_test(m,vcov='CR2',cluster=d$code,inverse_var=FALSE,coefs='fall')
        se <- cr$SE[1];df <- cr$df_Satt[1]
        row$lo <- coef-qt(.975,df)*se
        row$hi <- coef+qt(.975,df)*se
        row$p <- cr$p_Satt[1]
        row$df <- df
      }
      results[[key]] <<- row
    }
  }
}
keys <- c('wage','nonwage','education','share','rel_health','rel_nonwage','health','total_wage','health_share','budget')
calc(treat,'main',keys)
ctl <- c('gdp_pc_start','receipts_prior','education_prior','share_start')
calc(treat,'adjusted',keys,ctl,c('during','later','cumulative','change','postchange'))
calc(treat,'implicit',c('wage_implicit'),character(),c('early','prior','during','later','cumulative','change','postchange'))
check <- c('wage','rel_health','rel_nonwage','share')
for(k in c('receipts_total','budget'))calc(compare(z,k),k,check)
calc(subset(treat,year<2020),'before2020',check)
calc(subset(treat,fall==0|tax_share_during<0),'falling_share',check)
for(st in c('primary','lower','upper')){
  k <- paste0(st,c('_teachers','_density','_pupils','_age'))
  t <- treat[complete.cases(treat[unlist(lapply(k,function(x)paste0(x,c('_early','_prior','_during','_later'))))]),]
  calc(t,st,k)
}
# Match each fall to the nearest stable change in the same calendar year.
pairs <- list()
for(i in which(treat$fall==1)){
  a <- treat[i,]
  b <- treat[treat$fall==0 & treat$year==a$year,]
  idx <- c('gdp_pc_start','receipts_prior','share_start')
  distance <- abs(sweep(as.matrix(b[idx]),2,as.numeric(a[idx])))
  distance <- sweep(distance,2,c(70,15,20),'/')
  score <- rowSums(distance^2)
  score[apply(distance,1,max)>1] <- Inf
  if(!any(is.finite(score)))next
  c <- b[which.min(score),]
  v <- cbind(a[c('code','year')],control=c$code)
  for(k in c(idx,paste0(check,'_during'),paste0(check,'_prior'),paste0(check,'_later'))){
    v[[k]] <- a[[k]]-c[[k]]
  }
  pairs[[i]] <- v
}
pr <- do.call(rbind,pairs)
if(!is.null(pr))write.csv(pr,'matches.csv',row.names=FALSE)
out <- do.call(rbind,results)
out$holm <- p.adjust(out$p,'holm')
write.csv(out,'estimates.csv',row.names=FALSE)
write.csv(do.call(rbind,support),'support.csv',row.names=FALSE)
print(do.call(rbind,support))
print(subset(out,holm<.05))
print(nrow(out))
