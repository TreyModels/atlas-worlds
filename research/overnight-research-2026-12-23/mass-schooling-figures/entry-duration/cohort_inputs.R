# M49 codes identify the same systems in the Wittgenstein Centre historical data.
args <- commandArgs(trailingOnly=TRUE)
load(file.path(args[1],"past_epop.rda"))
key <- c(BRB=52,CAN=124,CHL=152,CHN=156,CUB=192,DMA=212,FJI=242,GBR=826,GRC=300,
         IDN=360,ISL=352,JAM=388,KAZ=398,KGZ=417,KHM=116,KNA=659,KOR=410,LCA=662,
         MAR=504,MDV=462,MKD=807,MUS=480,PER=604,SRB=688,SYC=690,UKR=804,URY=858,VCT=670,ZAF=710)
d <- subset(past_epop, country_code %in% key & year %in% c(2000,2005,2010,2015,2020) &
            age %in% c("20--24","25--29"))
d$code <- names(key)[match(d$country_code,key)]
write.csv(as.data.frame(d),"cohort_input.csv",row.names=FALSE)
