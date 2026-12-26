# Input: the Statistics Canada bulk ZIP, table 37-10-0007-01.
a <- read.csv(unz(commandArgs(TRUE)[1],"37100007.csv"),fileEncoding="UTF-8-BOM")
a <- subset(a,GEO!="Canada" & Sex=="Total, sex" & Grade %in% paste("Grade",6:9) & is.finite(VALUE) & VALUE>0)
a$year <- as.integer(substr(a$REF_DATE,1,4))
a$grade <- sub("Grade ","",a$Grade)
stopifnot(!anyDuplicated(a[c("GEO","year","grade")]))
write.csv(a[c("GEO","year","grade","VALUE","STATUS")],"source_cells.csv",row.names=FALSE)
target <- list(); slopes <- list()
for (i in c(6,8)) {
  d <- expand.grid(GEO=unique(a$GEO),year=sort(unique(a$year)))
  get <- function(grade,off) {
    g <- a[a$grade==grade,]
    log(g$VALUE[match(paste(d$GEO,d$year+off),paste(g$GEO,g$year))])
  }
  for(k in c(i,i+1)) {
    d[[paste0("x",k)]] <- get(k,0)-get(k,-3)
    for(gap in 0:1) d[[paste0("y",k,gap)]] <- get(k,gap+3)-get(k,gap)
  }
  d <- na.omit(d)
  G <- length(unique(d$GEO));N <- nrow(d)
  stopifnot(G>=8,N>=20)
  write.csv(d,paste0("windows",i,".csv"),row.names=FALSE)
  controls <- model.matrix(~factor(GEO)+factor(year),d)
  residFE <- function(v) qr.resid(qr(controls),v)
  scores <- list(); betas <- numeric()
  for(gap in 0:1) for(k in c(i,i+1)){
    x <- residFE(d[[paste0("x",k)]])
    y <- residFE(d[[paste0("y",2*i+1-k,gap)]])
    b <- sum(x*y)/sum(x*x)
    scores[[length(scores)+1]] <- as.numeric(rowsum(x*(y-b*x),d$GEO))/sum(x*x)
    betas <- c(betas,b)
  }
  V <- crossprod(do.call(cbind,scores))*G/(G-1)*(N-1)/(N-qr(controls)$rank-1)
  stats <- function(v,label){
    b <- sum(v*betas);se <- sqrt(drop(t(v)%*%V%*%v));q <- qt(.975,G-1)
    data.frame(grade=i,label=label,systems=G,windows=N,b=b,lo=b-q*se,hi=b+q*se,p=2*pt(-abs(b/se),G-1))
  }
  for(k in 1:4) slopes[[length(slopes)+1]] <- stats(diag(4)[,k],c("adjacent_forward","adjacent_reverse","gap_forward","gap_reverse")[k])
  for(k in 1:3) target[[length(target)+1]] <- stats(list(c(1,0,0,0),c(1,-1,0,0),c(1,0,-1,0))[[k]],c("positive","forward_minus_reverse","adjacent_minus_gap")[k])
}
r <- do.call(rbind,target);r$holm <- p.adjust(r$p,"holm");r$pass <- r$b>0 & r$holm<.05
write.csv(r,"score.csv",row.names=FALSE); write.csv(do.call(rbind,slopes),"slopes.csv",row.names=FALSE);print(r)
