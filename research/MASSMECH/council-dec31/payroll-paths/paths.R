library(clubSandwich)
a <- read.csv('annual.csv')
w <- read.csv('../smoothing/windows.csv')
stopifnot(!anyDuplicated(a[c('code','year')]),!anyDuplicated(w[c('code','year')]))
at <- function(k,j)a[[k]][match(paste(w$code,w$year+j),paste(a$code,a$year))]
exposure <- function(j)paste(w$code,w$year+j)%in%paste(w$code,w$year)
a$price <- 100*log(a$deflator_wdi)
a$budget <- 100*log(a$b_total_expend)-a$price-a$population
a$overall <- a$budget+a$population
diff_at <- function(k,j=0,n=1)at(k,j)-at(k,j-n)
test <- list()
estimate <- function(d,label,exposure,keys,controls=character(),modes='during',country=FALSE,indicator=FALSE){
  if(indicator)d <- d[ave(d[[exposure]],d$year,FUN=function(x)length(unique(x)))==2,]
  if(nrow(d)<10)return()
  d$weight <- 1/ave(d$year,d$code,FUN=length)
  arm <- if(indicator)sapply(0:1,function(i)length(unique(d$code[d[[exposure]]==i])))else c(NA,NA)
  for(key in keys){
    for(period in modes){
      d$y <- switch(period,change=d[[paste0(key,'_during')]]-d[[paste0(key,'_prior')]],d[[paste0(key,'_',period)]])
      terms <- c(exposure,if(length(unique(d$year))>1)'factor(year)',controls,if(country)'factor(code)')
      fit <- lm(reformulate(terms,'y'),d,weights=weight)
      b <- unname(coef(fit)[exposure])
      row <- data.frame(sample=label,exposure=exposure,item=key,period=period,windows=nrow(d),countries=length(unique(d$code)),
          treated=arm[2],controls=arm[1],estimate=b,df=NA,lo=NA,hi=NA,p=NA,loo_min=NA,loo_max=NA)
      if(is.finite(b) && fit$df.residual>2 && (if(indicator)min(arm)>=10 else length(unique(d$code))>=10)){
        sn <- tryCatch(coef_test(fit,vcov='CR2',cluster=d$code,inverse_var=FALSE,coefs=exposure),error=function(e)NULL)
        if(!is.null(sn) && is.finite(sn$df_Satt[1])){
          row$df <- sn$df_Satt[1]
          if(row$df>=5){
            row$lo <- b-qt(.975,row$df)*sn$SE[1]
            row$hi <- b+qt(.975,row$df)*sn$SE[1]
            row$p <- sn$p_Satt[1]
          }
        }
      }
      if(label%in%c('primary all','primary cuts') && !indicator){
        loo <- sapply(unique(d$code),function(id){
          sub <- d[d$code!=id,]
          unname(coef(lm(reformulate(terms,'y'),sub,weights=weight))[exposure])
        })
        row$loo_min <- min(loo,na.rm=TRUE)
        row$loo_max <- max(loo,na.rm=TRUE)
      }
      test[[length(test)+1]] <<- row
    }
  }
}
stages <- list(primary='primary',secondary=c('lower','upper'),all=c('primary','lower','upper'))
staff <- list()
summary <- list()
for(stage in names(stages)){
  f <- stages[[stage]]
  prefix <- switch(stage,primary='prim_',secondary='sec_',all='')
  wage <- paste0('b_wages_',prefix,'educ')
  expenditure <- paste0('b_',prefix,'educ')
  a$pay <- 100*log(ifelse(a[[wage]]>0,a[[wage]],NA))-a$price
  a$relative <- 100*log(a[[wage]]/(a$b_total_expend-a[[wage]]))
  a$share <- 100*a[[wage]]/a$b_total_expend
  a$matched <- a[[wage]]>0 & a[[expenditure]]>a[[wage]] & a[[expenditure]]<=a$b_educ & a[[wage]]<=a$b_wages_educ
  for(k in c('teachers','pupils','age')){
    v <- paste0(f,'_',k)
    a[[k]] <- 100*log(rowSums(exp(a[v]/100)))
    a$matched <- a$matched & is.finite(a[[k]])
  }
  a$intensity <- a$teachers-a$pupils
  a$capacity <- a$teachers-a$age
  a$reach <- a$pupils-a$age
  a$ratio <- a$pay-a$teachers
  valid <- function(j){
    ok <- at('matched',j)%in%TRUE
    for(g in f){
      ratio <- exp((at(paste0(g,'_pupils'),j)-at(paste0(g,'_teachers'),j))/100)
      ok <- ok & ratio>=3 & ratio<=100
      for(k in c('entry','duration')){
        x <- paste0(g,'_',k)
        ok <- ok & at(x,j)==at(x,-1)
      }
    }
    ok %in% TRUE
  }
  d <- w[c('code','year','state','cut','budget_during','gdp_pc_start')]
  d$stage <- stage
  d$prior <- valid(-2) & exposure(-1)
  d$later <- valid(1) & exposure(1)
  d$share_start <- at('share',-1)
  keys <- c('teachers','pupils','age','intensity','capacity','reach')
  for(k in c(keys,'pay','relative','ratio','share','primary_grade1_loss')){
    for(j in -1:1)d[[paste0(k,c('_prior','_during','_later')[j+2])]] <- diff_at(k,j)
  }
  d <- d[valid(0)&valid(-1),]
  d$payroll <- d$pay_during/10
  d$relative_payroll <- d$relative_during/10
  d$screen <- abs(d$pay_during)<100*log(2) & abs(d$teachers_during)<100*log(2)
  d$share_up <- d$share_during>0
  d$pay_up <- d$pay_during>0
  d$teacher_up <- d$teachers_during>0
  d$pupil_up <- d$pupils_during>0
  d$loss_observed <- is.finite(d$primary_grade1_loss_during)
  staff[[stage]] <- d
  for(state in c('cut','stable','growth','mild')){
    for(k in c('pay_up','share_up')){
      for(b in c(FALSE,TRUE)){
        z <- d[d$state==state & d[[k]]==b,]
        if(!nrow(z))next
        l <- z[z$loss_observed,]
        summary[[length(summary)+1]] <- data.frame(stage=stage,state=state,exposure=k,positive=b,windows=nrow(z),systems=length(unique(z$code)),
           teachers=sum(z$teacher_up),pupils=sum(z$pupil_up),both=sum(z$teacher_up & z$pupil_up),
           intensity=sum(z$intensity_during>0),capacity=sum(z$capacity_during>0),age=sum(z$age_during>0),reach=sum(z$reach_during>0),
           teachers_down=sum(z$teachers_during<0),payroll_retained=sum(z$pay_during>=0),payroll_retained_staff_down=sum(z$pay_during>=0 & z$teachers_during<0),
           mean_ratio=mean(tapply(z$ratio_during,z$code,mean)),loss_n=nrow(l),loss_systems=length(unique(l$code)),loss_down=sum(l$primary_grade1_loss_during<0))
      }
    }
  }
  if(stage!='primary')next
  for(k in c('payroll','relative_payroll')){
    for(label in c('all','cuts')){
      z <- if(label=='all')d else subset(d,cut)
      estimate(z,paste(stage,label),k,keys,'budget_during')
      estimate(subset(z,screen),paste(stage,label,'screen'),k,keys,'budget_during')
      v <- subset(z,prior)
      ctl <- c('budget_during','gdp_pc_start','teachers_prior','pupils_prior','age_prior','pay_prior','share_start')
      estimate(v,paste(stage,label,'controls'),k,keys,ctl)
      estimate(subset(v,later),paste(stage,label,'timing'),k,keys,'budget_during',c('prior','during','later'))
      if(label=='all')estimate(v,paste(stage,label,'within'),k,keys,ctl,country=TRUE)
    }
  }
}
write.csv(do.call(rbind,staff),'staff.csv',row.names=FALSE)
write.csv(do.call(rbind,summary),'staff-counts.csv',row.names=FALSE)
sector <- c('educ','health')
a$accounts <- TRUE
for(s in sector){
  wage <- a[[paste0('b_wages_',s)]]
  cap <- a[[paste0('b_capex_',s)]]
  total <- a[[paste0('b_',s)]]
  residual <- total-wage-cap
  a$accounts <- a$accounts & wage>0 & cap>0 & residual>=0
  for(k in c('w','c','r','t')){
    amount <- switch(k,w=wage,c=cap,r=residual,t=total)
    key <- paste0(s,k)
    a[[key]] <- 100*log(ifelse(amount>0,amount,NA))-a$price-a$population
    a[[paste0(key,'_level')]] <- amount
    a[[paste0(key,'_share')]] <- 100*amount/a$b_total_expend
    a[[paste0(key,'_sector')]] <- 100*amount/total
  }
  a[[paste0(s,'_wc')]] <- a[[paste0(s,'w')]]-a[[paste0(s,'c')]]
  a[[paste0(s,'_wr')]] <- a[[paste0(s,'w')]]-a[[paste0(s,'r')]]
}
a$ewhw <- a$educw-a$healthw
a$ratio_ok <- a$budget_gdp>=.03 & a$budget_gdp<=1
a$comb <- 100*log(a$b_educ+a$b_health)-a$price-a$population
a$capital <- 100*log(ifelse(a$b_capex_educ+a$b_capex_health>0,a$b_capex_educ+a$b_capex_health,NA))-a$price-a$population
a$both_cap_share <- 100*(a$b_capex_educ+a$b_capex_health)/a$b_total_expend
a$both_share <- 100*(a$b_educ+a$b_health)/a$b_total_expend
eligible <- function(j,n){
  ok <- rep(TRUE,nrow(w))
  for(i in 0:n){
    ok <- ok & at('accounts',j-i)%in%TRUE
    if(i<n)ok <- ok & exposure(j-i)
  }
  ok
}
episodes <- list()
counts <- list()
for(n in 1:3){
  d <- w[c('code','year')]
  d$years <- n
  d$prior <- eligible(-n,n)
  d$later <- eligible(n,n)
  d$screen <- rep(TRUE,nrow(w))
  d$declines <- 0
  for(i in 0:n){
    d$screen <- d$screen & at('ratio_ok',-i)%in%TRUE
    if(i<n){
      d$declines <- d$declines+as.integer(diff_at('budget',-i)<0)
      for(k in c('educw','healthw'))d$screen <- d$screen & abs(diff_at(k,-i))<100*log(2)
    }
  }
  amounts <- c('educw','educc','educr','educt','healthw','healthc','healthr','healtht')
  keys <- c('educ_wc','educ_wr','health_wc','health_wr','ewhw','educw_share','healthw_share','educw_sector','healthw_sector')
  for(k in unique(c('budget','general','tax','comb','capital',amounts,paste0(amounts,'_share'),paste0(amounts,'_sector'),keys))){
    d[[paste0(k,'_start')]] <- at(k,-n)
    d[[paste0(k,'_during')]] <- diff_at(k,0,n)
    d[[paste0(k,'_prior')]] <- diff_at(k,-n,n)
    d[[paste0(k,'_later')]] <- diff_at(k,n,n)
    d[[paste0(k,'_cumulative')]] <- diff_at(k,n,2*n)
  }
  d <- d[eligible(0,n),]
  for(k in amounts){
    d[[paste0(k,'_total')]] <- d[[paste0(k,'_during')]]+diff_at('population',0,n)[eligible(0,n)]
    d[[paste0(k,'_contrib')]] <- d[[paste0(k,'_sector_start')]]*expm1(d[[paste0(k,'_during')]]/100)
  }
  for(s in sector){
    val <- d[[paste0(s,'w_contrib')]]+d[[paste0(s,'c_contrib')]]+d[[paste0(s,'r_contrib')]]
    stopifnot(max(abs(val-d[[paste0(s,'t_contrib')]]),na.rm=TRUE)<1e-6)
    d[[paste0(s,'_absorb')]] <- d[[paste0(s,'t_during')]]<0 & d[[paste0(s,'c_contrib')]]<=.5*d[[paste0(s,'t_contrib')]]
  }
  for(p in c('prior','during','later','cumulative')){
    d[[paste0('both_wage_',p)]] <- 100*as.numeric(d[[paste0('educw_',p)]]>0 & d[[paste0('healthw_',p)]]>0)
    d[[paste0('both_shares_',p)]] <- 100*as.numeric(d[[paste0('educw_share_',p)]]>0 & d[[paste0('healthw_share_',p)]]>0)
  }
  d$cut <- d$budget_during< -5
  d$stable <- abs(d$budget_during)<=2
  d$first <- FALSE
  d$first[d$cut] <- !duplicated(d$code[d$cut])
  d$both_cap <- d$educc_during<0 & d$healthc_during<0
  d$capital_loss <- d$capital_during<0
  d$combined_loss <- d$comb_during<0
  capital_share <- at('both_cap_share',-n)[eligible(0,n)]
  sector_share <- at('both_share',-n)[eligible(0,n)]
  d$capital_contribution <- capital_share*expm1(d$capital_during/100)
  d$sector_contribution <- sector_share*expm1(d$comb_during/100)
  d$absorb <- d$combined_loss & d$capital_contribution<=.5*d$sector_contribution
  d$public_absorb <- d$cut & d$capital_contribution<=50*expm1(d$budget_during/100)
  d$cut_imf <- d$general_during< -5
  d$stable_imf <- abs(d$general_during)<=2
  d$taxfall <- d$tax_during< -5
  episodes[[n]] <- d
  z <- subset(d,cut)
  cases <- list(all=z,first=subset(z,first),each=subset(z,declines==n),multi=subset(z,declines>=2),
    agree=subset(z,cut_imf),tax=subset(z,taxfall),screen=subset(z,screen),stable=subset(d,stable),
    sector_loss=subset(z,combined_loss),absorbed=subset(z,absorb),other_loss=subset(z,combined_loss & !absorb),
    prior_both=subset(z,prior & both_wage_prior==100),prior_cap=subset(z,prior & both_wage_prior==100 & absorb),
    prior_other=subset(z,prior & both_wage_prior==100 & combined_loss & !absorb))
  for(label in names(cases)){
    v <- cases[[label]]
    if(!nrow(v))next
    counts[[length(counts)+1]] <- data.frame(years=n,group=label,windows=nrow(v),systems=length(unique(v$code)),
       education_up=sum(v$educw_during>0),health_up=sum(v$healthw_during>0),both_up=sum(v$both_wage_during==100),
       both_total_up=sum(v$educw_total>0 & v$healthw_total>0),both_share_up=sum(v$both_shares_during==100),
       both_sector_shares_up=sum(v$educw_sector_during>0 & v$healthw_sector_during>0),
       education_cap_cut=sum(v$educc_during<0),health_cap_cut=sum(v$healthc_during<0),both_cap_cut=sum(v$both_cap),
       education_absorb=sum(v$educ_absorb),health_absorb=sum(v$health_absorb),combined_absorb=sum(v$absorb),
       public_absorb=sum(v$public_absorb),education_median=median(tapply(v$educw_during,v$code,mean)),
       health_median=median(tapply(v$healthw_during,v$code,mean)))
  }
  if(n==2)next
  keys <- c(keys,'both_wage','both_shares','educw','healthw','educc','healthc')
  d$fall <- as.integer(d$cut)
  for(label in c('budget','agree','screen')){
    z <- subset(d,cut|stable)
    if(label=='agree')z <- subset(z,(cut & cut_imf)|(stable & stable_imf))
    if(label=='screen')z <- subset(z,screen)
    estimate(z,paste(n,label),'fall',keys,indicator=TRUE)
    estimate(subset(z,prior),paste(n,label,'prior'),'fall',keys,modes=c('prior','during','change'),indicator=TRUE)
  }
}
write.csv(do.call(rbind,episodes),'accounts.csv',row.names=FALSE)
write.csv(do.call(rbind,counts),'account-counts.csv',row.names=FALSE)
r <- do.call(rbind,test)
r$holm <- p.adjust(r$p,'holm')
write.csv(r,'estimates.csv',row.names=FALSE)
print(c(rows=nrow(r),tests=sum(is.finite(r$p)),significant=sum(r$holm<.05,na.rm=TRUE)))
print(subset(r,holm<.05))
