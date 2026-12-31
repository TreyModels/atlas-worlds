# Broader teacher stock sample. See teacher-plan.md.
library(clubSandwich)
args <- commandArgs(trailingOnly=TRUE)
root <- if(length(args))args[1] else '..'
a <- read.csv(gzfile(file.path(root,'did-fifteen/national.csv.gz')))
f <- read.csv(file.path(root,'did-economy/structure.csv'))
stopifnot(!anyDuplicated(a[c('code','year')]),!anyDuplicated(f[c('code','stage','year')]))
a$receipts <- 100*log(ifelse(a$tax_share>0,a$tax_share/100,NA))+a$gdp_pc
a$receipts_total <- a$receipts+a$population
at <- function(k,j)a[[k]][match(paste(a$code,a$year+j),paste(a$code,a$year))]
compare <- function(d,k){
  v <- d[[paste0(k,'_during')]]
  d$fall <- ifelse(v< -5,1,ifelse(abs(v)<=2,0,NA))
  d <- d[!is.na(d$fall),]
  d[ave(d$fall,d$year,FUN=function(x)length(unique(x)))==2,]
}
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

for(st in c('primary','lower','upper')){
  u <- subset(f,stage==st)
  idx <- match(paste(a$code,a$year),paste(u$code,u$year))
  a$entry <- u$entry[idx]
  a$duration <- u$duration[idx]
  a$teachers <- a[[paste0(st,'_teachers')]]
  a$pupils <- a[[paste0(st,'_pupils')]]
  a$population_age <- a[[paste0(st,'_age')]]
  a$density <- a$teachers-a$population_age
  a$teachers_pupil <- a$teachers-a$pupils
  fields <- c('teachers','pupils','population_age','density','teachers_pupil','receipts','receipts_total','gdp_pc')
  v <- a[c('code','year')]
  v$stable <- TRUE
  ok <- rep(TRUE,nrow(a))
  for(j in -3:1){
    for(k in fields)ok <- ok & is.finite(at(k,j))
    for(k in c('entry','duration'))v$stable <- v$stable & !is.na(at(k,j)) & at(k,j)==at(k,-1)
  }
  for(k in fields){
    v[[paste0(k,'_start')]] <- at(k,-1)
    for(j in -2:1)v[[paste0(k,c('_early','_prior','_during','_later')[j+3])]] <- at(k,j)-at(k,j-1)
    v[[paste0(k,'_cumulative')]] <- at(k,1)-at(k,-1)
  }
  v <- v[ok,]
  keys <- fields[1:5]
  z <- compare(v,'receipts')
  z$level <- st
  cases[[st]] <- z
  ctl <- c('gdp_pc_start','receipts_prior','population_age_prior','teachers_prior','pupils_prior','teachers_pupil_start')
  modes <- c('during','later','cumulative','change','postchange')
  calc(z,paste(st,'baseline'),keys)
  calc(z,paste(st,'adjusted'),keys,ctl,modes)
  calc(subset(z,stable),paste(st,'stable'),keys,ctl,modes)
  calc(subset(z,year<2020),paste(st,'before2020'),keys,ctl,modes)
  calc(compare(v,'receipts_total'),paste(st,'total'),keys,ctl,modes)
  calc(subset(z,teachers_prior*teachers_early>0),paste(st,'prior_direction'),keys,ctl,modes)
  ratio <- z$teachers_pupil_start/100
  ratios <- cbind(ratio-z$teachers_pupil_prior/100-z$teachers_pupil_early/100,
                  ratio-z$teachers_pupil_prior/100,ratio,
                  ratio+z$teachers_pupil_during/100,ratio+z$teachers_pupil_cumulative/100)
  valid <- rowSums(exp(-ratios)<3 | exp(-ratios)>100)==0
  calc(z[valid,],paste(st,'reporting'),keys,ctl,modes)
  z <- z[ave(z$fall,z$code,FUN=function(u)length(unique(u)))==2,]
  calc(z,paste(st,'within'),keys,c('factor(code)',ctl),modes)
}
r <- do.call(rbind,results)
r$holm <- p.adjust(r$p,'holm')
a <- read.csv('estimates.csv')
r$holm_joint <- tail(p.adjust(c(a$p,r$p),'holm'),nrow(r))
write.csv(r,'teacher-estimates.csv',row.names=FALSE)
write.csv(do.call(rbind,support),'teacher-support.csv',row.names=FALSE)
write.csv(do.call(rbind,cases),'teacher-windows.csv',row.names=FALSE)
print(subset(r,holm_joint<.05))
print(nrow(r))

w <- do.call(rbind,cases)
counts <- do.call(rbind,lapply(split(w,list(w$level,w$fall)),function(x){
  prior <- x$teachers_prior>0
  rise <- x$teachers_during>0
  follow <- x$teachers_later>0
  data.frame(level=x$level[1],fall=x$fall[1],windows=nrow(x),prior=sum(prior),during=sum(rise),
     subsequent=sum(follow),above_both=sum(rise & x$teachers_cumulative>0),
     prior_during=sum(prior & rise),all_three=sum(prior & rise & follow))
}))
write.csv(counts,'teacher-counts.csv',row.names=FALSE)
