d <- read.csv("results.csv")
stopifnot(nrow(d)==148, sum(!is.na(d$r))==112, all.equal(d$holm,p.adjust(d$p, "holm", n=nrow(d))))
for (group in split(d,interaction(d$stage,d$indicator,d$sample,d$gap,drop=TRUE))) {
 stopifnot(nrow(group)==2, length(unique(group$windows))==1, length(unique(group$systems))==1)
}
stopifnot(all(d$r[!is.na(d$r)]<d$hi[!is.na(d$r)]),all(d$lo[!is.na(d$r)]<d$r[!is.na(d$r)]))
v <- subset(read.csv(gzfile("validation.csv.gz")),span<=10)
rec <- aggregate((v$truth>=v$lo90 & v$truth<=v$hi90)*1,list(stage=v$stage,indicator=v$indicator),mean)
chk <- merge(rec,read.csv("validation_summary.csv"))
stopifnot(nrow(chk)==15,max(abs(chk$x-chk$coverage90))<1e-10)
