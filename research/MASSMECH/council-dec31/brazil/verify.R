# Independent reproduction of the treatment coefficient and CR2 interval
# for two designs. Restrict to one state in the larger model for memory.
library(clubSandwich)
d <- read.csv('internal.csv')
for(key in c('main','later')){
 z <- subset(d,sample==key)
 if(key=='main')z <- subset(z,state==31)
 z$cell <- factor(z$cell)
 m <- lm(entryrate_post1~treated+cell,data=z,weights=w)
 cr <- coef_test(m,vcov='CR2',cluster=z$unit,inverse_var=FALSE,coefs='treated')
 b <- cr$beta[1];se <- cr$SE[1];df <- cr$df_Satt[1]
 print(data.frame(sample=key,estimate=b,se=se,df=df,p=cr$p_Satt[1]))
}
