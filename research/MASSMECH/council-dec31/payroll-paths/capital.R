library(clubSandwich)
a <- read.csv('accounts.csv')
e <- read.csv('estimates.csv')
out <- list()
for(n in c(1,3)){
  b <- subset(a,years==n & (cut|stable))
  b$fall <- as.integer(b$cut)
  b$avg <- (b$educc_sector_start+b$healthc_sector_start)/20
  b$educ <- b$educc_sector_start/10
  b$health <- b$healthc_sector_start/10
  for(label in c('all','prior','screen')){
    z <- switch(label,all=b,prior=subset(b,prior),screen=subset(b,screen))
    z <- z[ave(z$fall,z$year,FUN=function(x)length(unique(x)))==2,]
    z$weight <- 1/ave(z$fall,z$code,FUN=length)
    tr <- length(unique(z$code[z$fall==1]))
    co <- length(unique(z$code[z$fall==0]))
    keys <- list(avg=c('educw','healthw','both_wage'),educ=c('educw','educc'),health=c('healthw','healthc'))
    if(label=='screen')keys <- keys['avg']
    for(cap in names(keys)){
      for(k in keys[[cap]]){
        for(period in if(label=='prior')c('during','prior')else 'during'){
          z$outcome <- z[[paste0(k,'_',period)]]
          z$capital <- z[[cap]]
          variables <- c('fall*capital','factor(year)','educw_sector_start','healthw_sector_start')
          if(label=='prior' && period=='during')variables <- c(variables,'educw_prior','healthw_prior','budget_prior','educc_prior','healthc_prior')
          m <- lm(reformulate(variables,'outcome'),z,weights=weight)
          b1 <- unname(coef(m)['fall:capital'])
          row <- data.frame(years=n,sample=label,capital=cap,item=k,period=period,windows=nrow(z),treated=tr,controls=co,estimate=b1,lo=NA,hi=NA,p=NA,df=NA)
          if(min(tr,co)>=10 && is.finite(b1)){
            q <- coef_test(m,vcov='CR2',cluster=z$code,inverse_var=FALSE,coefs='fall:capital')
            row$df <- q$df_Satt[1]
            if(is.finite(row$df) && row$df>=5){
              row$lo <- b1-qt(.975,row$df)*q$SE[1]
              row$hi <- b1+qt(.975,row$df)*q$SE[1]
              row$p <- q$p_Satt[1]
            }
          }
          out[[length(out)+1]] <- row
        }
      }
    }
  }
}
r <- do.call(rbind,out)
p <- p.adjust(c(e$p,r$p),'holm')
e$holm_joint <- head(p,nrow(e))
r$holm_joint <- tail(p,nrow(r))
write.csv(e,'joint.csv',row.names=FALSE)
write.csv(r,'capital.csv',row.names=FALSE)
print(sum(is.finite(p)))
print(sum(p<.05,na.rm=TRUE))
print(subset(r,holm_joint<.05))
