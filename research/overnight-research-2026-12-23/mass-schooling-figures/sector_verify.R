# Recompute main comparisons from the released inputs using base R.
p <- read.csv(gzfile("sector_panel.csv.gz"))
r <- read.csv("sector_results.csv")
near <- function(x,y) stopifnot(abs(x-y)<1e-6)
for(i in which(r$spec=="main")){
  stage <- r$level[i]; a<-r$first[i]; b<-r$next.[i]; h<-r$span[i]
  z<-p[p$level==stage,c("code","year",a,b,"age")]
  waves<-lapply(0:2,function(j){
    v<-z; v$year<-v$year-j*h; names(v)[3:5]<-paste0(c("a","b","age"),j); v
  })
  g<-Reduce(function(x,y)merge(x,y,by=c("code","year")),waves)
  vals<-as.matrix(g[,setdiff(names(g),c("code","year"))])
  g<-g[complete.cases(vals)&rowSums(vals<=0,na.rm=TRUE)==0,]
  g<-g[ave(g$year,g$code,FUN=length)>=2,]
  g$x<-log(g$a1/g$a0);g$y<-log(g$b2/g$b1)
  g$ag<-log(g$age1/g$age0)
  form<-~log(a0)+log(b0)+ag+factor(code)+factor(year)
  near(cor(resid(lm(update(form,x~.),g)),resid(lm(update(form,y~.),g))),r$r[i])
  near(nrow(g),r$windows[i])
}
b<-read.csv('family_budget_intervals.csv'); b<-subset(b,hhcomp=='A2_DCH' & spec=='main')
m<-lm(y~x+budget_change+factor(year),b)
a<-qr.coef(qr(model.matrix(m)),diag(nrow(b)))['x',]
scores<-tapply(a*resid(m),b$code,sum)
G<-length(scores);N<-nrow(b)
se<-sqrt(sum(scores^2)*G/(G-1)*(N-1)/m$df.residual)
res<-read.csv('family_budget_estimates.csv');ref<-subset(res,household=='A2_DCH' & spec=='main' & adjust_budget=='True')
near(coef(m)['x'],ref$elasticity);near(coef(m)['x']-qt(.975,G-1)*se,ref$low)
near(coef(lm(edu_change~x+budget_change+factor(year),b))['x']-1,ref$elasticity)
cat("Verified the main sector correlations and counts, the main family elasticity and its clustered interval.\n")
