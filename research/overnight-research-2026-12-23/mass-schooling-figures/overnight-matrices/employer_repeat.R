# Run in this directory. Use consecutive observed survey waves, up to ten years apart.
d <- read.csv(gzfile("../../surplus-actors-dec26/modern_windows.csv.gz"))
d <- subset(d, actor=="employer" & h==3 & future==3)
rows <- list()
for (measure in unique(d$measure)) for (stage in unique(d$outcome)) {
  g <- d[d$measure==measure & d$outcome==stage,]
  g <- g[order(g$code,g$year),]
  stopifnot(!anyDuplicated(g[c("code","year")]))
  end <- g[-1,]
  start <- head(g,-1)
  keep <- start$code==end$code & end$year-start$year<=10
  a <- start[keep,]
  b <- end[keep,]
  lag <- b$year-a$year
  for (direction in c("employer_first","school_first")) {
    employer <- direction=="employer_first"
    dat <- data.frame(code=a$code,year=a$year,lag=lag,income=a$income,
      x=if(employer) a$x else a$baseline, baseline=if(employer) a$baseline else a$x,
      change=if(employer) (b$baseline-a$baseline)/lag else (b$x-a$x)/lag)
    # Differences are annualised. Adjust for starting outcome and linear calendar trend.
    model <- lm(change~x+baseline+income+year+lag,data=dat)
    X <- model.matrix(model)
    stopifnot(model$rank==ncol(X))
    bread <- solve(crossprod(X))
    scores <- rowsum(X*resid(model),dat$code)
    G <- nrow(scores); N <- nrow(X)
    se <- sqrt((bread%*%crossprod(scores)%*%bread)[2,2]*G/(G-1)*(N-1)/(N-model$rank))
    beta <- coef(model)[2]; width <- qt(.975,G-1)*se
    rows[[length(rows)+1]] <- data.frame(measure,stage,direction,systems=G,windows=N,
      median_years=median(lag),beta,lo=beta-width,hi=beta+width,p=2*pt(-abs(beta/se),G-1))
  }
}
res <- do.call(rbind,rows)
res$holm <- p.adjust(res$p,"holm")
write.csv(res,"employer_repeat.csv",row.names=FALSE)
print(res[,c("stage","direction","systems","p","holm")])
