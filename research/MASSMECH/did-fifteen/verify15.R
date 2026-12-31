# Replicate the same country and calendar comparisons with fixest
library(fixest)
root <- if(file.exists('../four-tests/03/inputs/source.csv.gz')) '..' else '/Users/treymenefee/code/atlas-wt-massmech-dec30/research/MASSMECH'
out <- if(file.exists('results.csv')) '.' else 'fifteen'
r <- read.csv(file.path(out,'results.csv'))
w <- read.csv(file.path(out,'windows.csv.gz'))
f <- read.csv(file.path(root,'four-tests/03/inputs/source.csv.gz'))
f <- f[order(f$code,f$year),]
f$i <- 100*log(f$primary_age*f$primary_intake/100)
f$r <- 100*log(f$lower_roll)
f$pa <- 100*log(f$primary_age)
f$la <- 100*log(f$lower_age)
at <- function(d,k,j){
  d[[k]][match(paste(d$code,d$year+j),paste(d$code,d$year))]
}
for(direction in c('forward','reverse')){
  x <- if(direction=='forward')'i' else 'r'
  y <- if(direction=='forward')'r' else 'i'
  for(gap in 0:1){
    name <- paste(direction,if(gap==1)'gap' else 'shared')
    v <- w[w$test==1 & w$name==name,]
    z <- merge(v,f,by=c('code','year'))
    z$x <- (at(f,x,0)-at(f,x,-3))[match(paste(z$code,z$year),paste(f$code,f$year))]/10
    for(k in c(x,y,'pa','la')){
      z[[paste0(k,'0')]] <- at(f,k,-3)[match(paste(z$code,z$year),paste(f$code,f$year))]
    }
    z$pre <- (at(f,y,-3)-at(f,y,-6))[match(paste(z$code,z$year),paste(f$code,f$year))]
    z$y <- (at(f,y,3+gap)-at(f,y,gap))[match(paste(z$code,z$year),paste(f$code,f$year))]
    z$pa <- z$pa-z$pa0
    z$la <- z$la-z$la0
    for(mode in c('main','earlier','trend')){
      fml <- switch(mode,main=y~x+i0+r0+pre+pa+la|code+year,earlier=pre~x+i0+r0+pa+la|code+year,trend=y~x+i0+r0+pre+pa+la|code[year]+year)
      fit <- feols(fml,data=z,vcov=~code,fixef.rm="none")
      row <- r[r$test==1 & r$name==name & r$mode==mode,]
      stopifnot(nobs(fit)==row$windows,abs(coef(fit)['x']-row$estimate)<1e-6)
    }
  }
}
cat('All 12 pipeline coefficients independently replicated.\n')
