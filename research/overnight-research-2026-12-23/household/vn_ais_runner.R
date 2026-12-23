.libPaths(c(normalizePath('Rlib'),.libPaths()))
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu='fail',warn=-1)
# Synthetic audit: domain estimates must preserve the full sample design.
synthetic <- data.frame(stratum=rep(1:2,each=4),psu=rep(1:4,each=2),w=rep(1,8),y=c(1,3,2,4,2,4,3,5),d=c(1,1,1,0,1,1,1,0))
sd <- svydesign(id=~psu,strata=~stratum,weights=~w,data=synthetic,nest=TRUE)
stopifnot(abs(as.numeric(coef(svymean(~y,subset(sd,d==1))))-mean(synthetic$y[synthetic$d==1]))<1e-12)
D <- read.csv(file('stdin'),na.strings=c('','NA'),check.names=FALSE)
required <- c('v005','v021','v022','v025','v106','v133','v190','v201','v012')
if(!all(required %in% names(D)))stop('required variables missing')
D <- D[!is.na(D$v005)&D$v005>0&!is.na(D$v021)&!is.na(D$v022),,drop=FALSE]
D$wt <- D$v005/1e6
D$urban <- ifelse(D$v025==1,1,ifelse(D$v025==2,0,NA))
D$agegroup <- ifelse(D$v012>=25&D$v012<=34,'25-34',ifelse(D$v012>=35&D$v012<=44,'35-44',ifelse(D$v012>=45&D$v012<=49,'45-49',NA)))
D$education <- ifelse(D$v106 %in% c(0,1),'none_primary',ifelse(D$v106 %in% c(2,3),'secondary_plus',NA))
D$wealth <- ifelse(D$v190 %in% c(1,2),'bottom40',ifelse(D$v190 %in% c(3,4,5),'top60',NA))
D$parity <- ifelse(D$v201>=0&D$v201<=20,D$v201,NA)
# Weight, PSU and stratum are always from the full eligible design; domains are subset afterwards.
design <- svydesign(id=~v021,strata=~v022,weights=~wt,data=D,nest=TRUE)
benchmark <- tryCatch(svymean(~urban,design,na.rm=TRUE),error=function(e)NULL)
bench <- data.frame(survey='VN_AIS_2005',measure='urban_share',estimate=if(is.null(benchmark))NA_real_ else as.numeric(coef(benchmark)),se=if(is.null(benchmark))NA_real_ else as.numeric(SE(benchmark)),reference=.216,reference_se=.010)
bench$within_tolerance <- !is.na(bench$estimate)&abs(bench$estimate-.216)<=.015&abs(bench$se-.010)<=.005
bench$estimate<-round(bench$estimate,4);bench$se<-round(bench$se,4);write.csv(bench,'vn_ais_benchmark.csv',row.names=FALSE,na='')
result <- list();idx<-0
for(age in c('25-34','35-44','45-49'))for(edu in c('none_primary','secondary_plus'))for(res in c('urban','rural'))for(wealth in c('bottom40','top60')){
 dom <- !is.na(D$agegroup)&D$agegroup==age&!is.na(D$education)&D$education==edu&!is.na(D$urban)&D$urban==as.integer(res=='urban')&!is.na(D$wealth)&D$wealth==wealth&!is.na(D$parity)
 n <- sum(dom);idx<-idx+1
 if(n<30){result[[idx]]<-data.frame(age=age,education=edu,residence=res,wealth=wealth,n_rounded=NA,parity_mean=NA,se=NA,status='suppressed_or_unavailable');next}
 est<-tryCatch(svymean(~parity,subset(design,dom)),error=function(e)NULL)
 if(is.null(est)){result[[idx]]<-data.frame(age=age,education=edu,residence=res,wealth=wealth,n_rounded=round(n/10)*10,parity_mean=NA,se=NA,status='design_inference_unavailable');next}
 result[[idx]]<-data.frame(age=age,education=edu,residence=res,wealth=wealth,n_rounded=round(n/10)*10,parity_mean=as.numeric(coef(est)),se=as.numeric(SE(est)),status=if(bench$within_tolerance)'complete' else 'benchmark_mismatch')
}
cells<-do.call(rbind,result);cells$parity_mean<-round(cells$parity_mean,3);cells$se<-round(cells$se,3);write.csv(cells,'vn_ais_parity_cells.csv',row.names=FALSE,na='')
# Paired design-covariance contrasts for the two released education domains.
contrast_rows<-list();j<-0
for(age in c('25-34','35-44','45-49'))for(res in c('urban','rural'))for(wealth in c('bottom40','top60')){
 common<-!is.na(D$agegroup)&D$agegroup==age&!is.na(D$urban)&D$urban==as.integer(res=='urban')&!is.na(D$wealth)&D$wealth==wealth&!is.na(D$parity)&!is.na(D$education)
 nlo<-sum(common&D$education=='none_primary');nhi<-sum(common&D$education=='secondary_plus');j<-j+1
 if(nlo<30 || nhi<30){contrast_rows[[j]]<-data.frame(age=age,residence=res,wealth=wealth,difference=NA,se=NA,p=NA,status='suppressed_or_unavailable');next}
 est<-tryCatch({dd<-subset(design,common);by<-svyby(~parity,~education,dd,svymean,covmat=TRUE,na.rm=TRUE);svycontrast(by,c(-1,1))},error=function(e)NULL)
 if(is.null(est)){contrast_rows[[j]]<-data.frame(age=age,residence=res,wealth=wealth,difference=NA,se=NA,p=NA,status='design_inference_unavailable');next}
 b<-as.numeric(coef(est));se<-as.numeric(SE(est));pv<-if(is.finite(se)&&se>0)2*pt(-abs(b/se),df=degf(design)) else NA_real_
 contrast_rows[[j]]<-data.frame(age=age,residence=res,wealth=wealth,difference=b,se=se,p=pv,status=if(bench$within_tolerance)'complete' else 'benchmark_mismatch')
}
contrasts<-do.call(rbind,contrast_rows);contrasts$q_BY<-NA_real_;ok<-which(!is.na(contrasts$p));contrasts$q_BY[ok]<-p.adjust(contrasts$p[ok],method='BY');contrasts$difference<-round(contrasts$difference,3);contrasts$se<-round(contrasts$se,3);contrasts$p<-round(contrasts$p,4);contrasts$q_BY<-round(contrasts$q_BY,4);write.csv(contrasts,'vn_ais_parity_contrasts.csv',row.names=FALSE,na='')
cat('status: complete; benchmark ',if(bench$within_tolerance)'within tolerance' else 'mismatch', '; only aggregate outputs written\n',sep='')
