year<-commandArgs(trailingOnly=TRUE)[1];if(!year%in%c('2020','2022'))stop('unsupported wave')
D<-read.csv(file('stdin'),na.strings=c('','NA'),check.names=FALSE);D<-D[!is.na(D$gender)&D$gender==0&!is.na(D$weight)&D$weight>0,,drop=FALSE]
D$agegroup<-ifelse(D$age>=25&D$age<=34,'25-34',ifelse(D$age>=35&D$age<=44,'35-44',ifelse(D$age>=45&D$age<=49,'45-49',NA)))
D$edu<-ifelse(D$education%in%c(1,2),'none_primary',ifelse(D$education%in%3:8,'junior_secondary_plus',NA));D$res<-ifelse(D$urban==1,'urban',ifelse(D$urban==0,'rural',NA))
R<-list();i<-0
for(age in c('25-34','35-44','45-49'))for(res in c('urban','rural'))for(edu in c('none_primary','junior_secondary_plus')){
 dom<-!is.na(D$agegroup)&D$agegroup==age&!is.na(D$res)&D$res==res&!is.na(D$edu)&D$edu==edu&!is.na(D$intent)&D$intent%in%c(0,1);n<-sum(dom);yes<-sum(dom&D$intent==1,na.rm=TRUE);no<-sum(dom&D$intent==0,na.rm=TRUE);i<-i+1
 if(n<30||yes<30||no<30){R[[i]]<-data.frame(wave=year,age=age,residence=res,education=edu,n_rounded=NA,weighted_yes=NA,status='suppressed_or_unavailable');next}
 R[[i]]<-data.frame(wave=year,age=age,residence=res,education=edu,n_rounded=round(n/10)*10,weighted_yes=round(weighted.mean(D$intent[dom],D$weight[dom]),3),status='conditional_on_numeric_response_design_unverified')
}
write.csv(do.call(rbind,R),paste0('cfps_',year,'_intentions.csv'),row.names=FALSE,na='')
