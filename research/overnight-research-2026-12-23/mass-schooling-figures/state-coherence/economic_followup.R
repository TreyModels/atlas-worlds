# Compare economic and urban trajectories where all three services could expand.
d <- read.csv("followup_inputs.csv")
d <- subset(d,pmax(sec_base,dtp3_base,electricity_base)<90)
d$joint <- with(d,as.integer(pmin(sec,dtp3,electricity)>=5))
rows <- list()
for(outcome in c("income","urban")) {
  fields <- paste0(outcome,c("_base","_pre","_during","_post"))
  g <- d[complete.cases(d[fields]),]
  g$base <- g[[fields[1]]]
  g$pre <- g[[fields[2]]]
  for(period in c("during","post")) {
    g$y <- g[[paste0(outcome,"_",period)]]
    fit <- lm(y~joint+base+pre+sec_base+dtp3_base+electricity_base+factor(year),g)
    X <- model.matrix(fit);inv <- solve(crossprod(X));scores <- rowsum(X*resid(fit),g$code)
    n <- nrow(X); G <- nrow(scores)
    se <- sqrt((inv%*%crossprod(scores)%*%inv)[2,2]*G/(G-1)*(n-1)/(n-fit$rank))
    b <- unname(coef(fit)["joint"])
    rows[[length(rows)+1]] <- data.frame(outcome,period,systems=G,windows=n,joint_windows=sum(g$joint),
      adjusted_difference=b,lower=b-qt(.975,G-1)*se,upper=b+qt(.975,G-1)*se,p=2*pt(-abs(b/se),G-1))
  }
}
a <- do.call(rbind,rows);a$holm <- p.adjust(a$p,"holm");print(a);write.csv(a,"economic_followup.csv",row.names=FALSE)
