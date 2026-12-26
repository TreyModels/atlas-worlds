d <- read.csv('results.csv')
p <- read.csv(gzfile('pairs.csv.gz'))
m <- subset(d,spec=='primary_match')
stopifnot(nrow(d)==72,nrow(m)==8,all.equal(m$holm_main8,p.adjust(m$p,'holm')),
          all.equal(d$holm_all,p.adjust(d$p,'holm',n=72)))
for(i in seq_len(nrow(m))){
 v <- subset(p,stage==m$stage[i]&service==m$service[i]&spec=='primary_match')
 x <- v[[paste0('delta_',m$service[i])]]
 y <- v[[paste0('change_',m$stage[i])]]
 stopifnot(nrow(v)==m$records[i],all(x>=10),max(abs(v$delta_log_income))<=.25,
           max(abs(v$delta_urban))<=10,max(abs(v[[paste0('delta_',m$stage[i])]]))<=5,
           abs(10*sum(y)/sum(x)-m$estimate[i])<1e-7)
 for(gr in split(v,v$year)) stopifnot(!anyDuplicated(c(gr$high,gr$low)))
}
mi <- read.csv('imputed_match.csv')
stopifnot(nrow(mi)==6,all(mi$low<0 & mi$high>0))
