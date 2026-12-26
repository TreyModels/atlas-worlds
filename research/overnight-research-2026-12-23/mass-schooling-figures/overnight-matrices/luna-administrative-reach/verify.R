d <- read.csv('results.csv')
p <- read.csv(gzfile('pairs.csv.gz'))
m <- subset(d,spec=='primary_match')
stopifnot(nrow(d)==108,nrow(m)==12,all.equal(m$holm_main12,p.adjust(m$p,'holm')),
          all.equal(d$holm_all,p.adjust(d$p,'holm',n=108)))
for(i in seq_len(nrow(m))){
 v <- subset(p,stage==m$stage[i]&service==m$service[i]&spec=='primary_match')
 x <- v[[paste0('delta_',m$service[i])]]
 y <- v[[paste0('change_',m$stage[i])]]
 unit <- if(m$service[i]=="police") 50 else 1
 stopifnot(nrow(v)==m$records[i],all(x>=unit-1e-8),max(abs(v$delta_log_income))<=.25,
           max(abs(v$delta_urban))<=10,max(abs(v[[paste0('delta_',m$stage[i])]]))<=5,
           abs(unit*sum(y)/sum(x)-m$estimate[i])<1e-6)
 for(gr in split(v,v$year)) stopifnot(!anyDuplicated(c(gr$high,gr$low)))
}
mi <- read.csv('imputed_match.csv')
stopifnot(nrow(mi)==9,all(mi$low<0 & mi$high>0))
