# Completion is a separate youth-cohort outcome. Mothers' fertility is not its denominator.
d <- read.csv("places_country_inputs.csv")
results <- list()
for (source in c("lifetime","reported_DHS")){
  for (stage in c("lower","upper")){
    z <- d[d$measure==source,]
    z$y <- z[[stage]]
    z$start_school <- z[[paste0(stage,"0")]]
    z$x <- log((z$f0-z$fewer)/z$f0)/log(.9)
    f <- y ~ x + f0 + primary0 + primary + start_school + base_income + factor(region)
    if (source=="reported_DHS") f <- update(f, . ~ . + survey_first + survey_last)
    z <- z[complete.cases(model.frame(f,z,na.action=na.pass)),]
    m <- lm(f,z)
    X <- model.matrix(m)
    a <- qr.coef(qr(X),diag(nrow(X)))["x",]
    usable <- abs(1-hatvalues(m))>1e-8
    stopifnot(all(abs(a[!usable])<1e-7))
    se <- sqrt(sum((a[usable]*resid(m)[usable]/(1-hatvalues(m)[usable]))^2))
    b <- unname(coef(m)["x"]); delta <- qt(.975,m$df.residual)*se
    results[[paste(source,stage)]] <- data.frame(source=source,stage=stage,countries=nrow(z),points_per_10_percent_fewer_births=b,low=b-delta,high=b+delta,codes=paste(sort(z$code),collapse=" "))
  }
}
write.csv(do.call(rbind,results),"family_completion_estimates.csv",row.names=FALSE)
