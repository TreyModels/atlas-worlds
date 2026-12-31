library(clubSandwich)
x <- read.csv('windows.csv')
first <- read.csv('estimates.csv')
x$other_budget <- x$budget_during + 100*log((100-x$ew_share_start-x$ew_share_during)/(100-x$ew_share_start))
arm <- function(b)ifelse(b< -5,1,ifelse(abs(b)<=2,0,NA))
x$boost <- arm(x$budget_during)
x$imf <- arm(x$general_during)
x$agree <- ifelse(x$boost==x$imf,x$boost,NA)
x$net <- arm(x$other_budget)
x$screen <- x$range & abs(x$ew_during)<100*log(2) & abs(x$hw_during)<100*log(2)
x$base <- as.integer(x$taxfall)
x$cut_growth <- ifelse(x$taxfall,ifelse(x$cut,1,ifelse(x$state=='growth',0,NA)),NA)
all <- list()
for(k in c('boost','agree','imf','net','cut_growth')){
  for(screen in c(FALSE,TRUE)){
    z <- x[!is.na(x[[k]]) & x$five & (!screen|x$screen),]
    z$fall <- z[[k]]
    z <- z[ave(z$fall,z$year,FUN=function(a)length(unique(a)))==2,]
    if(!nrow(z))next
    z$weight <- 1/ave(z$fall,z$code,FUN=length)
    n <- sapply(0:1,function(i)length(unique(z$code[z$fall==i])))
    for(item in c('ew','hw','ew_share','hw_share','ew_hw','ew_other','ew_eo')){
      for(period in c('early','prior','during','change','later','cumulative')){
        z$y <- if(period=='change')z[[paste0(item,'_during')]]-z[[paste0(item,'_prior')]] else z[[paste0(item,'_',period)]]
        m <- lm(y~fall+factor(year),data=z,weights=weight)
        b <- unname(coef(m)['fall'])
        row <- data.frame(sample=k,screen=screen,item=item,period=period,n=nrow(z),countries=length(unique(z$code)),
               treated=n[2],control=n[1],est=b,lo=NA,hi=NA,p=NA,df=NA,loo_min=NA,loo_max=NA)
        if(min(n)>=10 && is.finite(b)){
          u <- tryCatch(coef_test(m,vcov='CR2',cluster=z$code,inverse_var=FALSE,coefs='fall'),error=function(e)NULL)
          if(!is.null(u) && is.finite(u$df_Satt[1]) && u$df_Satt[1]>=5){
            row$df <- u$df_Satt[1]
            row$lo <- b-qt(.975,row$df)*u$SE[1]
            row$hi <- b+qt(.975,row$df)*u$SE[1]
            row$p <- u$p_Satt[1]
          }
        }
        if(period %in% c('during','change')){
          estimates <- sapply(unique(z$code),function(id){
            h <- subset(z,code!=id)
            h <- h[ave(h$fall,h$year,FUN=function(a)length(unique(a)))==2,]
            h$weight <- 1/ave(h$fall,h$code,FUN=length)
            if(nrow(h)==0)return(NA)
            coef(lm(y~fall+factor(year),data=h,weights=weight))['fall']
          })
          row$loo_min <- min(estimates,na.rm=TRUE)
          row$loo_max <- max(estimates,na.rm=TRUE)
        }
        all[[length(all)+1]] <- row
      }
    }
  }
}
p <- do.call(rbind,all)
adjusted <- p.adjust(c(first$p,p$p),'holm')
first$holm_joint <- head(adjusted,nrow(first))
p$holm_joint <- tail(adjusted,nrow(p))
p$holm <- p.adjust(p$p,'holm')
write.csv(p,'review.csv',row.names=FALSE)
write.csv(first,'joint.csv',row.names=FALSE)
print(subset(first,holm_joint<.05))
print(subset(p,holm_joint<.05))
print(sum(!is.na(adjusted)))
