library(clubSandwich)
a <- read.csv('annual.csv')
stopifnot(!anyDuplicated(a[c('code','year')]))
a$good <- a$valid=='True'
a$strict <- as.integer(a$strict)
a$inrange <- a$budget_gdp>=.03 & a$budget_gdp<=1
a$price <- 100*log(a$deflator_wdi)
a$budget <- 100*log(a$b_total_expend)-a$price-a$population
a$alt <- 100*log(a$gdp_current_lcu_wdi/a$gdp_constant_lcu_wdi)
a$absolute <- a$budget+a$population
a$ratio <- log(a$budget_gdp)
a$sub_e <- a$b_subnat_spend_educ/a$b_educ
a$sub_h <- a$b_subnat_spend_health/a$b_health
a$foreign <- a$b_total_expend_foreign/a$b_total_expend
keys <- c('ew','eo','hw','ho','other')
amount <- with(a,list(ew=b_wages_educ,eo=b_educ-b_wages_educ,hw=b_wages_health,
                       ho=b_health-b_wages_health,other=b_total_expend-b_educ-b_health))
for(k in keys){
  a[[k]] <- 100*log(ifelse(amount[[k]]>0,amount[[k]],NA))-a$price-a$population
  a[[paste0(k,'_share')]] <- 100*amount[[k]]/a$b_total_expend
  a[[paste0(k,'_abs')]] <- a[[k]]+a$population
  a[[paste0(k,'_alt')]] <- a[[k]]+a$price-a$alt
}
a$edu_share <- 100*a$b_wages_educ/a$b_educ
a$health_share <- 100*a$b_wages_health/a$b_health
a$ew_hw <- a$ew-a$hw
a$ew_eo <- a$ew-a$eo
a$ew_other <- a$ew-a$other
a$hw_ho <- a$hw-a$ho
a$sector <- a$ew_eo-a$hw_ho
gaps <- c('ew_hw','ew_eo','ew_other','hw_ho','sector')
variables <- c('budget','absolute','general','tax','gdp_pc','population','ratio','sub_e','sub_h','foreign',
               keys,paste0(keys,'_share'),paste0(keys,'_abs'),paste0(keys,'_alt'),'edu_share','health_share',gaps)
at <- function(k,j)a[[k]][match(paste(a$code,a$year+j),paste(a$code,a$year))]
v <- a[c('code','year')]
for(k in variables){
  v[[paste0(k,'_start')]] <- at(k,-1)
  for(j in -2:1)v[[paste0(k,c('_early','_prior','_during','_later')[j+3])]] <- at(k,j)-at(k,j-1)
  v[[paste0(k,'_cumulative')]] <- at(k,1)-at(k,-1)
}
ok <- function(j) at('good',j)%in%TRUE & at('good',j-1)%in%TRUE & abs(at('ratio',j)-at('ratio',j-1))<log(2)
v$prior <- ok(-1)%in%TRUE
v$five <- v$prior & ok(-2)%in%TRUE & ok(1)%in%TRUE
v$four <- v$prior & ok(1)%in%TRUE
v$strict <- at('strict',-1)==1 & at('strict',0)==1
v$range <- at('inrange',-1) & at('inrange',0)
v <- v[ok(0)%in%TRUE,]
for(k in keys){
  v[[paste0(k,'_contrib')]] <- v[[paste0(k,'_share_start')]]*expm1(v[[paste0(k,'_during')]]/100)
  relative <- 100*log1p(v[[paste0(k,'_share_during')]]/v[[paste0(k,'_share_start')]])
  stopifnot(max(abs(v[[paste0(k,'_during')]]-v$budget_during-relative))<1e-6)
}
stopifnot(max(abs(rowSums(v[paste0(keys,'_contrib')])-100*expm1(v$budget_during/100)))<1e-6)
v$taxfall <- v$tax_during< -5
v$cut <- v$budget_during< -5
v$state <- ifelse(v$cut,'cut',ifelse(abs(v$budget_during)<=2,'stable',ifelse(v$budget_during>2,'growth','mild')))
v$group <- paste(ifelse(is.na(v$taxfall),'missing',ifelse(v$taxfall,'fall','other')),v$state,sep='_')
write.csv(v,'windows.csv',row.names=FALSE)
s <- subset(v,taxfall & cut)
stopifnot(nrow(s)==29,length(unique(s$code))==22)
weighted <- function(x,k){
  means <- tapply(x[[k]],x$code,mean)
  mean(means)
}
stats <- list()
for(z in c(split(v,v$group),list(all_falls=subset(v,taxfall),all_cuts=subset(v,cut)))){
  name <- if(length(unique(z$group))==1)z$group[1] else if(all(z$taxfall,na.rm=TRUE))'all_falls' else 'all_cuts'
  for(k in c('budget',keys)){
    field <- paste0(k,'_during')
    baseline <- z[[field]]
    total <- z[[paste0(if(k=='budget')'absolute' else paste0(k,'_abs'),'_during')]]
    share <- if(k=='budget')rep(NA,nrow(z))else z[[paste0(k,'_share_during')]]
    stats[[length(stats)+1]] <- data.frame(group=name,item=k,windows=nrow(z),systems=length(unique(z$code)),
       volume_up=sum(baseline>0),total_up=sum(total>0),share_up=sum(share>0),volume_and_share_up=sum(baseline>0 & share>0),
       share_only=sum(baseline<=0 & share>0),volume_only=sum(baseline>0 & share<=0),
       growth=weighted(z,field),absolute=mean(tapply(total,z$code,mean)),
       share=mean(tapply(share,z$code,mean)),contribution=if(k=='budget')NA else weighted(z,paste0(k,'_contrib')))
  }
}
write.csv(do.call(rbind,stats),'accounts.csv',row.names=FALSE)
sensitivity <- list(main=s,strict=subset(s,strict),range=subset(s,range),before2020=subset(s,year<2020),
   absolute=subset(s,absolute_during< -5),general=subset(s,general_during< -5))
audit <- list()
for(label in names(sensitivity)){
  z <- sensitivity[[label]]
  for(k in c('budget',keys,paste0(keys,'_share'),'edu_share','health_share',gaps,paste0(keys,'_alt'))){
    field <- paste0(k,'_during')
    a1 <- tapply(z[[field]],z$code,mean)
    loo <- (sum(a1)-a1)/(length(a1)-1)
    audit[[length(audit)+1]] <- data.frame(sample=label,item=k,windows=nrow(z),countries=length(a1),
       growth=mean(a1),median=median(a1),positive=sum(z[[field]]>0),loo_min=min(loo),loo_max=max(loo))
  }
}
write.csv(do.call(rbind,audit),'checks.csv',row.names=FALSE)
traj <- list()
for(label in c('prior','four','five')){
  z <- s[s[[label]],]
  for(k in c('budget',keys,gaps,'edu_share','health_share')){
    row <- data.frame(sample=label,item=k,windows=nrow(z),countries=length(unique(z$code)))
    for(j in c('early','prior','during','later','cumulative')){
      row[[j]] <- if((j=='early' && label!='five')||(j %in% c('later','cumulative') && label=='prior')) NA else weighted(z,paste0(k,'_',j))
    }
    row$restored <- if(label=='prior')NA else sum(z[[paste0(k,'_cumulative')]]>=0)
    traj[[length(traj)+1]] <- row
  }
}
write.csv(do.call(rbind,traj),'trajectories.csv',row.names=FALSE)
results <- list()
for(period in c('during','change','placebo')){
  z <- switch(period,during=s,change=subset(s,prior),placebo=subset(s,five))
  for(k in gaps){
    y <- switch(period,during=z[[paste0(k,'_during')]],change=z[[paste0(k,'_during')]]-z[[paste0(k,'_prior')]],
                placebo=z[[paste0(k,'_prior')]]-z[[paste0(k,'_early')]])
    series <- tapply(y,z$code,mean)
    u <- t.test(series)
    results[[length(results)+1]] <- data.frame(sample='paired',item=k,period=period,windows=nrow(z),countries=length(series),
         exposed=length(series),controls=NA,estimate=mean(series),lo=u$conf.int[1],hi=u$conf.int[2],df=length(series)-1,p=u$p.value)
  }
}
groups <- list(growth=subset(v,taxfall & (cut|state=='growth')),stable=subset(v,taxfall & (cut|state=='stable')),
               other_cut=subset(v,cut & !is.na(taxfall)),all_budget=subset(v,cut | state=='stable'))
for(label in names(groups)){
  z <- groups[[label]]
  z$fall <- as.integer(if(label=='other_cut')z$taxfall else z$cut)
  for(period in c('during','change','adjusted')){
    if(period!='during')z <- subset(z,prior)
    controls <- if(period=='adjusted')c('gdp_pc_start','ew_share_start','hw_share_start','tax_prior','budget_prior')else character()
    if(length(controls))z <- z[complete.cases(z[controls]),]
    z <- z[ave(z$fall,z$year,FUN=function(j)length(unique(j)))==2,]
    if(!nrow(z))next
    z$weight <- 1/ave(z$fall,z$code,FUN=length)
    n <- sapply(0:1,function(j)length(unique(z$code[z$fall==j])))
    for(k in c(gaps,'ew','hw','ew_share','hw_share')){
      z$outcome <- z[[paste0(k,'_during')]]
      if(period=='change')z$outcome <- z$outcome-z[[paste0(k,'_prior')]]
      covars <- c('fall',if(length(unique(z$year))>1)'factor(year)',controls,if(period=='adjusted')paste0(k,'_prior'))
      m <- lm(reformulate(covars,'outcome'),z,weights=weight)
      row <- data.frame(sample=label,item=k,period=period,windows=nrow(z),countries=length(unique(z$code)),
         exposed=n[2],controls=n[1],estimate=unname(coef(m)['fall']),lo=NA,hi=NA,df=NA,p=NA)
      if(min(n)>=10 && is.finite(row$estimate) && m$df.residual>2){
        cr <- tryCatch(coef_test(m,vcov='CR2',cluster=z$code,inverse_var=FALSE,coefs='fall'),error=function(e)NULL)
        if(!is.null(cr)){
          row$df <- cr$df_Satt[1]
          if(is.finite(row$df) && row$df>=5){
            row$lo <- row$estimate-qt(.975,row$df)*cr$SE[1]
            row$hi <- row$estimate+qt(.975,row$df)*cr$SE[1]
            row$p <- cr$p_Satt[1]
          }
        }
      }
      results[[length(results)+1]] <- row
    }
  }
}
r <- do.call(rbind,results)
r$holm <- p.adjust(r$p,'holm')
write.csv(r,'estimates.csv',row.names=FALSE)
print(subset(r,holm<.05))
print(c(rows=nrow(r),tested=sum(is.finite(r$p))))
print(table(v$group))
print(table(s$general_during< -5,useNA='always'))
