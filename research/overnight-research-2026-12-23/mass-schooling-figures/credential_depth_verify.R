# Base-R check of the two main interactions using country and anchor-year indicators.
d <- read.csv("credential_depth_windows.csv")
results <- read.csv("credential_depth_results.csv")
for(stage in unique(d$upper)){
    s <- subset(d, span==5 & upper==stage)
    s <- s[ave(s$year,s$code,FUN=length)>=2,]
    s$gain <- (s$lower1-s$lower0)/10
    s$form <- (s$formal-50)/10
    m <- lm(I(upper2-upper1) ~ gain*form + lower0 + upper0 + log_income + factor(code) + factor(year),data=s)
    ref <- subset(results, span==5 & upper==stage & spec=="early")
    stopifnot(abs(coef(m)['gain:form']-ref$estimate)<1e-7, nrow(s)==ref$windows, length(unique(s$code))==ref$systems)
    print(c(stage=stage, years=paste(range(s$year),collapse="-"), estimate=unname(coef(m)['gain:form'])))
}
