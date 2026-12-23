D<-read.csv(file('stdin'),na.strings=c('','NA'),check.names=FALSE)
D<-D[D$gender==0 & !is.na(D$gender) & !is.na(D$rswt_natcs22n) & D$rswt_natcs22n>0,,drop=FALSE]
D$agegroup<-ifelse(D$age>=25&D$age<=34,'25-34',ifelse(D$age>=35&D$age<=44,'35-44',ifelse(D$age>=45&D$age<=49,'45-49',NA)))
D$edu<-ifelse(D$cfps2022edu%in%c(1,2),'none_primary',ifelse(D$cfps2022edu%in%3:8,'junior_secondary_plus',NA))
D$urban<-ifelse(D$urban22==1,'urban',ifelse(D$urban22==0,'rural',NA))
D$children_u16<-ifelse(D$child16n>=0&D$child16n<=20,D$child16n,NA)
R<-list();i<-0
for(age in c('25-34','35-44','45-49'))for(res in c('urban','rural'))for(edu in c('none_primary','junior_secondary_plus')){
 dom<-!is.na(D$agegroup)&D$agegroup==age&!is.na(D$urban)&D$urban==res&!is.na(D$edu)&D$edu==edu&!is.na(D$children_u16);n<-sum(dom);i<-i+1
 if(n<30){R[[i]]<-data.frame(age=age,residence=res,education=edu,n_rounded=NA,mean_co_resident_under16=NA,status='suppressed_or_unavailable');next}
 R[[i]]<-data.frame(age=age,residence=res,education=edu,n_rounded=round(n/10)*10,mean_co_resident_under16=round(weighted.mean(D$children_u16[dom],D$rswt_natcs22n[dom]),3),status='weighted_descriptive_design_unverified')
}
write.csv(do.call(rbind,R),'cfps_2022_coresident_children.csv',row.names=FALSE,na='')
