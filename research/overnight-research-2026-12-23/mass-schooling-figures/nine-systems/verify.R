# Independent checks of the fixed-effects coefficients and key comparison counts.
args <- commandArgs(trailingOnly=FALSE)
path <- sub("^--file=", "", grep("^--file=", args, value=TRUE)[1])
setwd(dirname(normalizePath(path)))
w <- read.csv("panel_windows.csv")
results <- read.csv("panel_results.csv")
for (spec in unique(w$spec)) {
  a <- w[w$spec==spec,]
  repeat {
    keep <- ave(a$t,a$code,FUN=length)>1 & ave(a$t,a$t,FUN=length)>1
    if (all(keep)) break
    a <- a[keep,]
  }
  fit <- lm(upper~lower+teachers+low_age+up_age+factor(code)+factor(t),data=a)
  reported <- results[results$spec==spec & results$pop=="all",]
  stopifnot(nrow(a)==reported$windows[1],length(unique(a$code))==reported$systems[1])
  stopifnot(max(abs(coef(fit)[reported$term]-reported$coefficient))<1e-7)
}
m <- subset(read.csv("matches.csv"),rank==1 & design=="main")
stopifnot(nrow(m)==9, length(unique(m$control))==7)
o <- subset(read.csv("order.csv"), source=="unflagged_school" & baseline==2000 & scale==1 & a=="teachers" & b=="occupied" & code %in% m$case)
stopifnot(identical(o$code[o$first=="teachers"],"IND"),sum(o$first=="unresolved")==8)
s <- read.csv("support.csv")
stopifnot(sum(!is.na(s$primary_survey_contrast))==2,all(na.omit(s$primary_survey_contrast)>0),all(na.omit(s$primary_model_contrast)<0))
cat("Verified three panel regressions, match counts, timing and common-survey results.\n")
