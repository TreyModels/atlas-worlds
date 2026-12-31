# Retrospective comparison of changes in experience wording by recurring job.
# No policy assignment. Earlier trends are unobserved and the floor classifications
# and experience language can respond to the same changes in the work advertised.
library(clubSandwich)
args <- commandArgs(trailingOnly=TRUE)
root <- if(length(args)) args[1] else '..'
file <- file.path(root,'subic-occupations/matched.csv')
d <- read.csv(file)
stopifnot(nrow(d)==299L,!anyDuplicated(d[c('firm_id','title_id')]),!anyDuplicated(d$job_id))
tol <- 2e-6
a <- subset(d,pre_known>=.5 & post_known>=.5 & pre_college>=.5)
a$fall <- as.integer(a$post_college<a$pre_college-tol)
a$exp_change <- 100*(a$post_exp_signal-a$pre_exp_signal)
a$known_change <- 100*(a$post_known-a$pre_known)
a$college_change <- 100*(a$post_college-a$pre_college)
a$mention_change <- 100*(a$post_college_mention-a$pre_college_mention)
a$known_only_change <- 100*(a$post_college/a$post_known-a$pre_college/a$pre_known)
a$floor_low <- 100*(a$post_college-a$pre_college-1+a$pre_known)
a$floor_high <- 100*(a$post_college+1-a$post_known-a$pre_college)
a$robust_fall <- a$floor_high< -100*tol
a$robust_other <- a$floor_low>= -100*tol
a$leaves_room <- a$pre_exp_signal<1
a$repeat_both <- a$pre_n>=2 & a$post_n>=2
a$all_known <- a$pre_known==1 & a$post_known==1
a$within <- ave(a$fall,a$firm_id,FUN=function(v)length(unique(v)))==2
a$common_occupation <- a$occupation!=-1 & ave(a$fall,a$occupation,FUN=function(v)length(unique(v)))==2
a$common_title <- ave(a$fall,a$title_id,FUN=function(v)length(unique(v)))==2
a$room <- 100*(1-a$pre_exp_signal)
a$exp_up <- a$exp_change>100*tol
stopifnot(nrow(a)==99L,all(a$floor_low<=a$floor_high+100*tol))
write.csv(a,'jobs.csv',row.names=FALSE)
group_summary <- function(z,label){
  do.call(rbind,lapply(split(z,z$fall),function(x){
    data.frame(sample=label,fall=x$fall[1],jobs=nrow(x),employers=length(unique(x$firm_id)),
      exp_start=100*mean(x$pre_exp_signal),exp_end=100*mean(x$post_exp_signal),
      exp_change=mean(x$exp_change),exp_up=sum(x$exp_up),room=mean(x$room),
      known_change=mean(x$known_change),college_change=mean(x$college_change),
      mention_change=mean(x$mention_change),known_only_change=mean(x$known_only_change),
      robust_fall=sum(x$robust_fall),robust_other=sum(x$robust_other))
  }))
}
s <- list(all=a,repeat_both=subset(a,repeat_both),all_known=subset(a,all_known),
  common_occupation=subset(a,common_occupation),common_title=subset(a,common_title),
  same_employer=subset(a,within),room=subset(a,leaves_room),
  robust=subset(a,robust_fall|robust_other))
b <- a
b$fall <- as.integer(b$known_only_change< -100*tol)
s$known_only <- b
summ <- do.call(rbind,Map(group_summary,s,names(s)))
write.csv(summ,'groups.csv',row.names=FALSE)
occ <- aggregate(cbind(exp_change,known_change,college_change)~occupation+fall,a,mean)
occ$n <- aggregate(job_id~occupation+fall,a,length)$job_id
write.csv(occ,'occupations.csv',row.names=FALSE)
results <- list()
for(k in names(s)){
  z <- s[[k]]
  if(k=='same_employer')next
  n <- tapply(z$firm_id,z$fall,function(x)length(unique(x)))
  if(length(n)!=2 || min(n)<5)next
  rhs <- if(k=='common_occupation')'fall+factor(occupation)' else if(k=='common_title')'fall+factor(title_id)' else 'fall'
  fit <- lm(as.formula(paste('exp_change~',rhs)),z)
  cr <- coef_test(fit,vcov='CR2',cluster=z$firm_id)
  i <- match('fall',rownames(cr))
  beta <- cr$beta[i];se <- cr$SE[i];df <- cr$df_Satt[i]
  results[[k]] <- data.frame(test=k,jobs=nrow(z),employers=length(unique(z$firm_id)),
    estimate=beta,lo=beta-qt(.975,df)*se,hi=beta+qt(.975,df)*se,df=df,p=cr$p_Satt[i])
}
v <- subset(a,within)
e <- aggregate(cbind(exp_change,known_change,room)~firm_id+fall,v,mean)
e$n <- aggregate(job_id~firm_id+fall,v,length)$job_id
u <- merge(subset(e,fall==1),subset(e,fall==0),by='firm_id',suffixes=c('_fall','_other'))
u$diff <- u$exp_change_fall-u$exp_change_other
write.csv(u,'employers.csv',row.names=FALSE)
g <- t.test(u$diff)
results$employer <- data.frame(test='employer',jobs=nrow(v),employers=nrow(u),estimate=mean(u$diff),
  lo=g$conf.int[1],hi=g$conf.int[2],df=unname(g$parameter),p=g$p.value)
x <- u$diff[abs(u$diff)>100*tol]
results$sign <- data.frame(test='sign',jobs=nrow(v),employers=length(x),estimate=sum(x>0),lo=NA,hi=NA,df=NA,p=binom.test(sum(x>0),length(x))$p.value)
r <- do.call(rbind,results)
r$holm <- p.adjust(r$p,'holm')
write.csv(r,'estimates.csv',row.names=FALSE)
print(r)
print(summ[summ$sample %in% c('all','same_employer','all_known','known_only','robust'),])
print(u[,c('n_fall','n_other','diff')])
