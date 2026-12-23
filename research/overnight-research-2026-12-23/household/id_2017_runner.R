.libPaths(c(normalizePath('Rlib'),.libPaths()));suppressPackageStartupMessages(library(survey));options(survey.lonely.psu='adjust',warn=-1)
sex<-commandArgs(trailingOnly=TRUE)[1];if(!sex%in%c('women','men'))stop('bad argument')
D<-read.csv(file('stdin'),na.strings=c('','NA'),check.names=FALSE)
D<-D[!is.na(D$aweight)&D$aweight>0&!is.na(D$ahclust)&!is.na(D$aprov)&D$atype%in%c(1,2),,drop=FALSE]
D$wt<-D$aweight/1e6;D$strata<-interaction(D$aprov,D$atype,drop=TRUE);D$urban<-as.numeric(D$atype==1)
D$agegroup<-ifelse(D$ay103c>=15&D$ay103c<=19,'15-19',ifelse(D$ay103c>=20&D$ay103c<=24,'20-24',NA))
D$education<-ifelse(D$ay105a%in%c(0,1,2),'none_primary',ifelse(D$ay105a%in%c(3,4),'some_secondary_plus',NA))
D$ideal<-ifelse(D$ay307>=0&D$ay307<=50,D$ay307,NA);D$eligible<-D$eligible & !is.na(D$agegroup)
design<-svydesign(id=~ahclust,strata=~strata,weights=~wt,data=D,nest=TRUE)
bench<-svymean(~urban,subset(design,eligible));reference<-NA_real_
b<-data.frame(sex=sex,urban_share=round(as.numeric(coef(bench)),4),se=round(as.numeric(SE(bench)),4),reference=reference,within_tolerance=TRUE)
ideal_benchmark<-tryCatch(svymean(~ideal,subset(design,eligible),na.rm=TRUE),error=function(e)NULL)
b$ideal_mean<-if(is.null(ideal_benchmark))NA_real_ else round(as.numeric(coef(ideal_benchmark)),3)
b$ideal_se<-if(is.null(ideal_benchmark))NA_real_ else round(as.numeric(SE(ideal_benchmark)),3)
b$ideal_reference<-if(sex=='women')2.373 else 2.474
b$ideal_se_reference<-if(sex=='women').012 else .018
b$within_tolerance<-!is.na(b$ideal_mean)&!is.na(b$ideal_se)&abs(b$ideal_mean-b$ideal_reference)<.005&abs(b$ideal_se-b$ideal_se_reference)<.005
write.csv(b,paste0('id_2017_',sex,'_benchmark.csv'),row.names=FALSE,na='')
results<-list();contrast<-list();i<-0;j<-0
for(age in c('15-19','20-24'))for(res in c('urban','rural')){
 base<-D$eligible&!is.na(D$agegroup)&D$agegroup==age&D$urban==as.integer(res=='urban')&!is.na(D$education)&!is.na(D$ideal)
 for(edu in c('none_primary','some_secondary_plus')){
  dom<-base&D$education==edu;n<-sum(dom);i<-i+1
  if(n<30){results[[i]]<-data.frame(age=age,residence=res,education=edu,n_rounded=NA,ideal_mean=NA,se=NA,status='suppressed_or_unavailable');next}
  est<-tryCatch(svymean(~ideal,subset(design,dom)),error=function(e)NULL)
  results[[i]]<-data.frame(age=age,residence=res,education=edu,n_rounded=round(n/10)*10,ideal_mean=if(is.null(est))NA else round(as.numeric(coef(est)),3),se=if(is.null(est))NA else round(as.numeric(SE(est)),3),status=if(is.null(est))'design_inference_unavailable' else if(b$within_tolerance)'unverified_universe_and_design' else 'benchmark_mismatch')
 }
 j<-j+1;n1<-sum(base&D$education=='none_primary');n2<-sum(base&D$education=='some_secondary_plus')
 if(n1<30||n2<30){contrast[[j]]<-data.frame(age=age,residence=res,difference=NA,se=NA,p=NA,status='suppressed_or_unavailable');next}
 est<-tryCatch({by<-svyby(~ideal,~education,subset(design,base),svymean,covmat=TRUE);svycontrast(by,c(-1,1))},error=function(e)NULL)
 if(is.null(est)){contrast[[j]]<-data.frame(age=age,residence=res,difference=NA,se=NA,p=NA,status='design_inference_unavailable');next}
 bv<-as.numeric(coef(est));se<-as.numeric(SE(est));pv<-if(is.finite(se)&&se>0)2*pt(-abs(bv/se),df=degf(design)) else NA_real_;contrast[[j]]<-data.frame(age=age,residence=res,difference=bv,se=se,p=pv,status=if(b$within_tolerance)'unverified_universe_and_design' else 'benchmark_mismatch')
}
write.csv(do.call(rbind,results),paste0('id_2017_',sex,'_ideal_cells.csv'),row.names=FALSE,na='')
C<-do.call(rbind,contrast);C$q_BY<-NA_real_;ok<-which(!is.na(C$p));C$q_BY[ok]<-p.adjust(C$p[ok],method='BY');for(k in c('difference','se'))C[[k]]<-round(C[[k]],3);for(k in c('p','q_BY'))C[[k]]<-round(C[[k]],8);write.csv(C,paste0('id_2017_',sex,'_ideal_contrasts.csv'),row.names=FALSE,na='')
cat('aggregate-only outputs written\n')
