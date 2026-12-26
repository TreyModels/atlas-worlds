d <- read.csv('results.csv')
stopifnot(!anyDuplicated(d[c("stage","indicator","sample","gap","direction")]),
          nrow(d)==420, all.equal(d$holm,p.adjust(d$p,"holm",n=nrow(d))))
l <- subset(d, gap>=0)
for (g in split(l,interaction(l$stage,l$indicator,l$sample,l$gap,drop=TRUE))) {
 stopifnot(nrow(g)==2,g$windows[1]==g$windows[2],g$systems[1]==g$systems[2])
}
stopifnot(all(is.na(d$p)|d$systems>=10), all(d$r[!is.na(d$r)]>d$lo[!is.na(d$r)]))
