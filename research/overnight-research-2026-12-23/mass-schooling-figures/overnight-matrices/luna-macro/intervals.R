p <- commandArgs(TRUE)[1]
d <- read.csv(p)
d$lo <- tanh(d$z-qt(.975,d$df)*d$se)
d$hi <- tanh(d$z+qt(.975,d$df)*d$se)
d$p <- 2*pt(-abs(d$z/d$se),d$df)
d$holm <- p.adjust(d$p,"holm",n=nrow(d))
write.csv(d,p,row.names=FALSE,na="")
