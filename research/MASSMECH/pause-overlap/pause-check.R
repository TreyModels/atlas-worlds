# First eligible comparison per system. Test the association between a pause and
# later growth, using only pre-pause information for balance. No assigned treatment.
library(clubSandwich)
p <- subset(read.csv('did-dec31/pause_windows.csv'),stage=='upper')
p$pause <- as.integer(p$treated=='True')
d <- read.csv(gzfile('did-fifteen/national.csv.gz'))
stopifnot(!anyDuplicated(d[c('code','year')]),!anyDuplicated(p[c('code','t')]))
get <- function(k,j)d[[k]][match(paste(p$code,p$t+j),paste(d$code,d$year))]
p$prior <- get('upper_pupils',-3)-get('upper_pupils',-6)
p$age0 <- get('upper_age',-3)-get('upper_age',-6)
p$earlier <- get('upper_pupils',-6)-get('upper_pupils',-9)
p$priorup <- 100*(p$prior>0)
p$net <- p$roll-p$age
p$earlierup <- 100*(p$earlier>0)
p$increase <- 100*(p$roll>0)
p$teacher <- p$staff
p <- p[order(p$code,p$t),]
p <- p[complete.cases(p[c('log_income','baseline','prior','age0','earlier','roll','age')]),]
all <- p
for(sample in c('first','all')){
p <- if(sample=='first') all[!duplicated(all$code),] else all
p <- p[ave(p$pause,p$t,FUN=function(x)length(unique(x)))==2,]
print(table(p$pause))
p$year <- factor(p$t)
p$unadjusted <- 1
for(spec in c("calendar","balanced","earlier")){
formula <- switch(spec,calendar=pause~year,balanced=pause~year+log_income+baseline+before+prior+age0,earlier=pause~year+log_income+baseline+before+prior+age0+earlier+earlierup)
m <- glm(formula,data=p,family=binomial())
p$weight <- ifelse(p$pause==1,1-fitted(m),fitted(m))
p[[spec]] <- p$weight
print(sapply(split(p,p$pause),function(a)sum(a$weight)^2/sum(a$weight^2)))
if(spec=='calendar' && sample=='first')out <- list()
for(k in c('increase','roll','net','earlier','earlierup','prior','priorup','teacher')){
 a <- p[!is.na(p[[k]]),]
 f <- lm(reformulate('pause',k),data=a,weights=weight)
 cr <- coef_test(f,vcov='CR2',cluster=a$code,inverse_var=FALSE)
 b <- cr$beta[2];se <- cr$SE[2];q <- qt(.975,cr$df_Satt[2])
 out[[paste(sample,spec,k)]] <- data.frame(sample=sample,spec=spec,outcome=k,n=nrow(a),estimate=b,lo=b-q*se,hi=b+q*se,p=cr$p_Satt[2],pause=weighted.mean(a[[k]][a$pause==1],a$weight[a$pause==1]),rise=weighted.mean(a[[k]][a$pause==0],a$weight[a$pause==0]))
}
}
write.csv(p,paste0('pause-overlap/',sample,"-sample.csv"),row.names=FALSE)
}
r <- do.call(rbind,out)
r$holm <- p.adjust(r$p,'holm')
print(round(r[r$outcome=="increase",-c(1,2,3)],3))
write.csv(r,'pause-overlap/pause-results.csv',row.names=FALSE)
