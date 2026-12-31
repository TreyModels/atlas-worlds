# Differences in changes in upper and lower secondary schooling within one system.
# Future staffing growth may be a return to trend or a response to pupil growth.
# No policy assignment or inference about the quality of teaching.
library(clubSandwich)
args <- commandArgs(trailingOnly=TRUE)
root <- if(length(args)) args[1] else '..'
d <- subset(read.csv(file.path(root,'council-dec30/qualified_support/periods.csv')),level %in% c('lower','upper'))
stopifnot(!anyDuplicated(d[c('code','level','start')]))
stopifnot(all(abs(d$P0/d$T0/d$R0-1)<.0001),all(abs(d$P3/d$T3/d$R3-1)<.0001))
f <- function(h,tag){
  z <- merge(subset(d,level=='upper'),subset(d,level=='lower'),by=c('code','start'),suffixes=c('_u','_l'))
  z$start <- z$start-h
  z <- z[,!grepl('^(level|region)',names(z))]
  names(z)[-(1:2)] <- paste0(names(z)[-(1:2)],tag)
  z
}
w <- Reduce(function(x,y) merge(x,y,by=c('code','start')),list(f(-3,'_pre'),f(0,''),f(3,'_post')))
stopifnot(nrow(w)==121,length(unique(w$code))==23)
for (l in c('u','l'))for(k in c('P','T','R','S')){
  stopifnot(all(w[[paste0(k,'3_',l,'_pre')]]==w[[paste0(k,'0_',l)]]))
  stopifnot(all(w[[paste0(k,'3_',l)]]==w[[paste0(k,'0_',l,'_post')]]))
}
w$complete <- rowSums(w[grepl('complete_years',names(w))])==6
w$interior <- w$S0_u>=2 & w$S0_u<=98 & w$S0_l>=2 & w$S0_l<=98
w$same_source <- apply(w[grepl('^source',names(w))],1,function(x)length(unique(x))==1)
for(tag in c('_pre','','_post')){
  gap <- function(k,j)log(w[[paste0(k,j,'_u',tag)]]/w[[paste0(k,j,'_l',tag)]])
  diff <- function(k)100*(gap(k,3)-gap(k,0))
  w[[paste0('pupil',tag)]] <- diff('P')/10
  w[[paste0('teacher',tag)]] <- diff('T')
  w[[paste0('pressure',tag)]] <- diff('R')/10
  w[[paste0('share',tag)]] <- w[[paste0('S_pp_u',tag)]]-w[[paste0('S_pp_l',tag)]]
  w[[paste0('negative_staff',tag)]] <- -diff('T')/10
  stopifnot(max(abs(w[[paste0('pressure',tag)]]-w[[paste0('pupil',tag)]]-w[[paste0('negative_staff',tag)]]))<.005)
}
w$pressure0 <- 100*log(w$R0_u/w$R0_l)
w$teacher0 <- 100*log(w$T0_u/w$T0_l)
w$share0 <- w$S0_u-w$S0_l
w$year <- factor(w$start)
write.csv(w,'windows.csv',row.names=FALSE)
results <- list()
support <- list()
loo <- list()
fit <- function(a,measure,mode,form,terms){
  n <- length(unique(a$code))
  id <- paste(measure,mode,sep='_')
  support[[id]] <<- data.frame(measure=measure,mode=mode,systems=n,windows=nrow(a))
  if(n<10)return()
  a$weight <- 1/ave(a$start,a$code,FUN=length)
  m <- lm(form,data=a,weights=weight)
  cr <- coef_test(m,vcov='CR2',cluster=a$code,inverse_var=FALSE)
  for(k in terms){
    i <- match(k,rownames(cr))
    if(is.na(i))next
    b <- cr$beta[i];df <- cr$df_Satt[i];se <- cr$SE[i]
    results[[paste(id,k)]] <<- data.frame(measure=measure,mode=mode,term=k,systems=n,windows=nrow(a),estimate=b,lo=b-qt(.975,df)*se,hi=b+qt(.975,df)*se,df=df,p=cr$p_Satt[i])
  }
  if(mode=='main'){
    for(ex in unique(a$code)){
      q <- subset(a,code!=ex)
      b <- coef(lm(form,data=q,weights=weight))['pressure']
      loo[[paste(id,ex)]] <<- data.frame(measure=measure,omitted=ex,estimate=unname(b))
    }
  }
}
for(measure in c('teacher','share')){
  x <- paste0(measure,'0')
  y <- paste0(measure,'_post')
  before <- paste0(measure,'_pre')
  form <- reformulate(c('pressure','pressure0',x,before,'year'),y)
  fit(w,measure,'main',form,'pressure')
  fit(w,measure,'earlier',reformulate(c('pressure','year'),before),'pressure')
  fit(w,measure,'reverse',reformulate(c(measure,'pressure0',x,'pressure_pre','year'),'pressure_post'),measure)
  fit(subset(w,ave(start,code,FUN=length)>=2),measure,'country',update(form,.~.+factor(code)),'pressure')
  fit(subset(w,complete),measure,'complete',form,'pressure')
  fit(subset(w,interior),measure,'interior',form,'pressure')
  fit(w,measure,'components',reformulate(c('pupil','negative_staff','pressure0',x,before,'year'),y),c('pupil','negative_staff'))
  # Reparameterise to estimate the difference between the two component slopes.
  fit(w,measure,'difference',reformulate(c('pupil','I(pupil + negative_staff)','pressure0',x,before,'year'),y),'pupil')
}
r <- do.call(rbind,results)
r$holm <- p.adjust(r$p,method='holm')
write.csv(r,'estimates.csv',row.names=FALSE)
write.csv(do.call(rbind,support),'support.csv',row.names=FALSE)
write.csv(do.call(rbind,loo),'leave.csv',row.names=FALSE)
print(r[,c('measure','mode','term','systems','windows','estimate','p','holm')])
print(table(w$same_source))
