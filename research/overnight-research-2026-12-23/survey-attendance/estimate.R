library(survey)
options(survey.lonely.psu='adjust')
root <- path.expand('~/neon-boot/dhs-normalized')
files <- list.files(root,pattern='_person[.]csv$',recursive=TRUE,full.names=TRUE)
res <- list()
for (f in files) {
 d <- read.csv(f,na.strings=c('','NA','NaN','.'))
 cn <- unique(d$country); wave <- unique(d$wave)
 if(length(cn)!=1 || length(wave)!=1) stop('invalid file metadata')
 designok <- all(is.finite(d$weight) & d$weight>0 & !is.na(d$stratum) & !is.na(d$psu))
 if (!designok) {res[[length(res)+1]] <- data.frame(country=cn,wave=wave,sex='all',status='invalid_or_missing_design',n_rounded=NA,estimate=NA,se=NA,missing_pct=NA);next}
 des <- tryCatch(svydesign(ids=~psu,strata=~stratum,weights=~weight,data=d,nest=TRUE),error=function(e) NULL)
 if(is.null(des)){res[[length(res)+1]] <- data.frame(country=cn,wave=wave,sex='all',status='design_error',n_rounded=NA,estimate=NA,se=NA,missing_pct=NA);next}
 for (s in c('all','male','female')) {
  domain <- !is.na(d$age) & d$age>=12 & d$age<=14 & (s=='all' | (!is.na(d$sex) & d$sex==if(s=='male') 1 else 2))
  ok <- domain & !is.na(d$attendance) & d$attendance %in% c(0,1)
  n <- sum(ok); npsu <- length(unique(paste(d$stratum[ok],d$psu[ok])))
  missing_pct <- if(sum(domain)>0) round(100*sum(domain & !ok)/sum(domain),1) else NA
  if(n<30 || npsu<2 || degf(des)<1){res[[length(res)+1]] <- data.frame(country=cn,wave=wave,sex=s,status='suppressed_or_no_attendance',n_rounded=NA,estimate=NA,se=NA,missing_pct=NA);next}
  des$variables$domain_out <- ifelse(ok,d$attendance,NA_real_)
  v <- tryCatch(svymean(~domain_out,des,na.rm=TRUE),error=function(e) NULL)
  if(is.null(v) || !is.finite(SE(v)[1])){res[[length(res)+1]] <- data.frame(country=cn,wave=wave,sex=s,status='variance_error',n_rounded=NA,estimate=NA,se=NA,missing_pct=NA);next}
  res[[length(res)+1]] <- data.frame(country=cn,wave=wave,sex=s,status='ok',n_rounded=round(n/10)*10,estimate=as.numeric(coef(v)[1])*100,se=as.numeric(SE(v)[1])*100,missing_pct=missing_pct)
 }
}
out <- do.call(rbind,res)
write.csv(out,'research/overnight-research-2026-12-23/survey-attendance/estimates.csv',row.names=FALSE,na='')
cat('waves',length(files),'published cells',sum(out$status=='ok'),'blocked cells',sum(out$status!='ok'),'\n')
