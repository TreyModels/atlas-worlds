# Cross-check 2 private enrolment outcomes without Python's residualization code.
z=read.csv("aggregate.csv.gz",colClasses=c(stage="character"))
w=read.csv("comparison_windows.csv",colClasses=c(stage="character",source="character"))
sel=read.csv("slopes.csv",colClasses=c(stage="character"))
for (s in c("3","5T8")) {
  p=subset(w,stage==s & years==3 & gap==1 & unflagged=="False" & outcome=="private" & paired=="True")
  d=subset(z,stage==s)
  key=function(a,b) paste(a,b)
  v=function(lag) with(d,100*private/age)[match(key(p$code,p$year+lag),key(d$code,d$year))]
  stopifnot(max(abs(v(4)-v(1)-p$y))<1e-5)
  bysystem=tapply(p$y>0,list(p$code,p$x<0),mean)
  print(c(s,colMeans(bysystem)))
  for (k in c("private","public")){
    cols=c("code","year","hhGDP",k,"age","income","urban","fertility","wage_emp")
    a=d[,cols]
    a$y=100*a[[k]]/a$age
    a$income=100*log(a$income)
    b=a
    b$year=b$year+3
    g=na.omit(merge(a,b,by=c("code","year")))
    repeat {
      N=nrow(g)
      g=subset(g,ave(year,code,FUN=length)>1)
      g=subset(g,ave(year,year,FUN=length)>1)
      if(nrow(g)==N)break
    }
    fit=lm(I(y.x-y.y)~I(hhGDP.x-hhGDP.y)+I(income.x-income.y)+I(urban.x-urban.y)+I(fertility.x-fertility.y)+I(wage_emp.x-wage_emp.y)+factor(code)+factor(year),data=g)
    X=model.matrix(fit)
    meat=rowsum(X*resid(fit),g$code)
    V=solve(crossprod(X))
    G=nrow(meat)
    se=sqrt((V%*%crossprod(meat)%*%V)[2,2]*(G/(G-1))*((N-1)/df.residual(fit)))
    r=subset(sel,stage==s & outcome==k & adj=="True" & unflagged=="False" & direction=="together")
    stopifnot(nrow(r)==1,r$systems==G,r$windows==N,abs(coef(fit)[2]-r$slope)<1e-6,abs(se-r$se)<1e-6)
  }
}
cat("Four slopes and country-clustered standard errors agree.\n")
