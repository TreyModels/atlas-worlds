# Each panel keeps exactly the same systems and anchor years across its six fitted points.
d <- read.csv("estimates.csv")
pdf("direction-by-timing.pdf",width=8.4,height=4.9,useDingbats=FALSE)
par(mfrow=c(1,2),mar=c(3.8,2.3,2.4,0.7),oma=c(2.2,1,1.8,1))
for (measure in c("roll","staff")) {
  subset <- d[startsWith(d$test,paste0(measure,"_three_start_dates_")) & d$direction!="difference",]
  bounds <- if (measure=="roll") c(-2.5,6.5) else c(-3,17)
  plot.new()
  plot.window(xlim=bounds,ylim=c(0.5,3.5))
  abline(v=0,col="grey65",lty=2)
  for (j in 0:2) {
    for (forward in c(TRUE,FALSE)) {
      q <- subset[subset$test==paste0(measure,"_three_start_dates_",j) &
                    subset$direction==if (forward) "primary_first" else "secondary_first",]
      y <- 3-j+if (forward) .11 else -.11
      ink <- if (forward) "#194F68" else "#995620"
      segments(q$low,y,q$high,y,col=ink,lwd=1.8)
      points(q$effect,y,col=ink,pch=if (forward) 16 else 17,cex=1.05)
    }
  }
  axis(1,las=1,cex.axis=.85)
  axis(2,at=1:3,labels=c("+2","+1","0"),las=1,tick=FALSE,cex.axis=.85)
  title(if (measure=="roll") "Secondary pupils · 90 systems" else "Secondary teachers · 35 systems",cex.main=1.02)
  mtext("Difference in later growth (%)",side=1,line=2.35,cex=.8)
  if (measure=="roll") legend("bottomright",legend=c("Primary first","Secondary first"),
    col=c("#194F68","#995620"),pch=c(16,17),bty="n",cex=.8,bg="white")
}
mtext("Which level expanded first?",side=3,outer=TRUE,line=0,font=2,cex=1.2)
mtext("Rows show when the later period starts: at the earlier endpoint (0), one year later (+1), or two years later (+2).",side=1,outer=TRUE,line=.2,cex=.72)
mtext("Points show the association with 10% greater earlier growth. Lines show 95% intervals. Horizontal scales differ.",side=1,outer=TRUE,line=1.3,cex=.72)
invisible(dev.off())
