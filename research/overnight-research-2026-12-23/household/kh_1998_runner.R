D<-read.csv(file('stdin'),na.strings=c('','NA'),check.names=FALSE)
D<-D[!is.na(D$QWEIGHT)&D$QWEIGHT>0,,drop=FALSE]
D$agegroup<-ifelse(D$F106>=25&D$F106<=34,'25-34',ifelse(D$F106>=35&D$F106<=44,'35-44',ifelse(D$F106>=45&D$F106<=49,'45-49',NA)))
D$school<-ifelse(D$F107==1,'ever_attended',ifelse(D$F107==2,'never_attended',NA))
D$res<-ifelse(D$QURBRUR==1,'urban',ifelse(D$QURBRUR==2,'rural',NA))
D$parity<-ifelse(D$F208>=0&D$F208<=24,D$F208,NA)
R<-list();i<-0
for(age in c('25-34','35-44','45-49'))for(res in c('urban','rural'))for(school in c('never_attended','ever_attended')){
 dom<-!is.na(D$agegroup)&D$agegroup==age&!is.na(D$res)&D$res==res&!is.na(D$school)&D$school==school&!is.na(D$parity);n<-sum(dom);i<-i+1
 if(n<30){R[[i]]<-data.frame(age=age,residence=res,school=school,n_rounded=NA,mean_parity=NA,status='suppressed_or_unavailable');next}
 R[[i]]<-data.frame(age=age,residence=res,school=school,n_rounded=round(n/10)*10,mean_parity=round(weighted.mean(D$parity[dom],D$QWEIGHT[dom]),3),status='household_weight_descriptive_design_unverified')
}
write.csv(do.call(rbind,R),'kh_1998_parity_cells.csv',row.names=FALSE,na='')
