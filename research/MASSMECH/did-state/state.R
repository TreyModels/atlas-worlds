load("~/overnight-research-local/cross-level-dec26/vdem.RData")
keys=c("country_text_id","country_name","year","v2stfisccap_osp","v2strenadm_osp","v2stcritrecadm_osp","v2clrspct_osp","v3ststatag","v3stcensus","v3ststybpub","v2x_pubcorr","v2cltrnslw_osp")
s=vdem[,keys]
stopifnot(!anyDuplicated(s[,c('country_text_id','year')]))
write.csv(s,"state_vdem.csv",row.names=FALSE)
print(head(s[!is.na(s$v3ststatag),c('country_name','year','v3ststatag','v3stcensus')]))
print(table(s$country_name[s$v3ststatag==1 & !is.na(s$v3ststatag)])[1:8])
