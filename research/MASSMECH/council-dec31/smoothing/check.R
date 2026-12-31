library(clubSandwich)
a <- read.csv('annual.csv')
stopifnot(!anyDuplicated(a[c('code','year')]))
a$good <- a$valid=='True'
a$strict <- as.integer(a$strict)
a$inrange <- a$budget_gdp>=.03 & a$budget_gdp<=1
a$price <- 100*log(a$deflator_wdi)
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
  r <- abs(v[[paste0(k,'_during')]]-v$budget_during-relative)
  print(c(k,sum(!is.finite(r)),max(r,na.rm=TRUE)))
  print(v[which.max(r),c('code','year',paste0(k,'_share_start'))])
}
