d <- read.csv("estimates.csv")
groups <- data.frame(pair=c("stock_official","flow_official","stock_official","flow_official"),
                     test=c("all","all","shared_flow_stock","shared_flow_stock"),
                     label=c("Enrolment totals · 160 systems","Graduates and entrants · 43 systems",
                             "Enrolment totals · matched 40","Graduates and entrants · matched 40"))
pdf("upper-tertiary-directions.pdf",width=8.3,height=4.8,useDingbats=FALSE)
par(mar=c(4.7,13.2,3.3,1))
plot(NA,xlim=c(-5,5),ylim=c(.7,4.5),axes=FALSE,xlab="",ylab="")
abline(v=0,col="grey65",lty=2)
for (i in seq_len(nrow(groups))) {
  q <- subset(d,pair==groups$pair[i] & test==groups$test[i] & direction!="difference")
  for (j in 1:2) {
    early <- j==1
    a <- q[q$direction==if(early) "lower_first" else "higher_first",]
    y <- 5-i+if(early) .11 else -.11
    ink <- if(early) "#194F68" else "#995620"
    segments(a$low,y,a$high,y,col=ink,lwd=1.8)
    points(a$percent,y,pch=if(early) 16 else 17,col=ink,cex=1.05)
  }
}
axis(1,las=1,at=-5:5,cex.axis=.85)
axis(2,at=4:1,labels=groups$label,las=1,tick=FALSE,cex.axis=.88)
abline(h=2.5,col="grey90")
title("Which level grew first?",adj=0,line=1.65)
legend("topright",legend=c("Upper secondary first","Tertiary first"),col=c("#194F68","#995620"),pch=c(16,17),horiz=TRUE,bty="n",cex=.78,inset=c(0,-.03))
mtext("Later growth difference for 10% greater earlier growth (%)",side=1,line=2.35,cex=.85)
mtext("Lines show 95% intervals. Both matched rows use the same 193 windows.",side=1,line=3.6,cex=.72)
invisible(dev.off())
