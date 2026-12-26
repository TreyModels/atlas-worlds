d <- read.csv('matrix.csv')
stopifnot(nrow(d)==170, all(is.finite(d$p)), all(d$r>d$lo & d$r<d$hi),
          all.equal(d$holm,p.adjust(d$p,'holm')), sum(d$holm<.05)==1)
later <- subset(d,gap>=0)
rev <- merge(later,later,by.x=c("early","late","gap","sample"),by.y=c("late","early","gap","sample"))
stopifnot(nrow(rev)==nrow(later), all(rev$systems.x==rev$systems.y), all(rev$windows.x==rev$windows.y))
