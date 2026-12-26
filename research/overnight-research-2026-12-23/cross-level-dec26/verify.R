# Independent least-squares replay of the main three-year bidirectional slopes.
p <- read.csv(gzfile("annual_panel.csv.gz"))
e <- subset(read.csv("estimates.csv"), h==3 & gap==0 & variant=="main" & sample=="all")
pairs <- list(final_lower=c("primary_final","lower_roll"),
              final_lower_staff=c("primary_final","lower_staff"),
              upper_tertiary=c("upper_roll","tertiary_roll"),
              combined_graduates_bachelors=c("admin_grad","admin_bach"))
for (name in names(pairs)) {
  fields <- pairs[[name]]
  d <- p[,c("code","year",fields)]
  names(d)[3:4] <- c("x","y")
  d <- subset(d,is.finite(x) & x>0 & is.finite(y) & y>0)
  d$x <- 100*log(d$x)
  d$y <- 100*log(d$y)
  lagged <- function(offset,suffix) {
    a <- d
    a$year <- a$year-offset
    names(a)[3:4] <- paste0(c("x","y"),suffix)
    a
  }
  m <- Reduce(function(a,b) merge(a,b,by=c("code","year")),
              list(lagged(-3,0),lagged(0,1),lagged(3,2)))
  m <- subset(m,ave(year,code,FUN=length)>=2)
  m <- transform(m,xp=x1-x0,yp=y1-y0,xf=x2-x1,yf=y2-y1)
  forward <- lm(yf~xp+yp+x0+y0+factor(code)+factor(year),m)
  reverse <- lm(xf~yp+xp+x0+y0+factor(code)+factor(year),m)
  for (dir in c("forward","reverse")) {
    b <- if (dir=="forward") coef(forward)["xp"] else coef(reverse)["yp"]
    ref <- e[e$link==name & e$direction==dir,]
    stopifnot(nrow(ref)==1,nrow(m)==ref$windows,abs(b-ref$slope)<1e-7)
  }
}
cat("Eight coefficients and window counts independently reproduced.\n")
