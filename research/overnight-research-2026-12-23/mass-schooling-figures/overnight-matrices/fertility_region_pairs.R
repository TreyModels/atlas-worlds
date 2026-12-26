d <- read.csv("../feedback_pairs.csv")
d <- subset(d,method=="global_long" & measure=="post")
fields <- c("code","region","primary","fewer","lower","base_income","primary0","f0","lower0")
d <- na.omit(d[fields])
stopifnot(nrow(d)==111,!anyDuplicated(d$code))
d$x <- d$primary/10
run <- function(omit) {
  g <- d[!(d$region %in% omit),]
  a <- lm(fewer ~ x+base_income+primary0+f0+factor(region),g)
  b <- lm(lower ~ fewer+x+base_income+primary0+f0+lower0+factor(region),g)
  data.frame(omitted=paste(omit,collapse=" / "),systems=nrow(g),
    school_to_fewer=unname(coef(a)["x"]),fewer_to_completion=unname(coef(b)["fewer"]))
}
result <- do.call(rbind,c(list(run(character(0))),combn(sort(unique(d$region)),2,run,simplify=FALSE)))
stopifnot(abs(result$school_to_fewer[1]-.16714)<.0001,abs(result$fewer_to_completion[1]-8.79853)<.001)
write.csv(result,"fertility_region_pairs.csv",row.names=FALSE)
print(summary(result[-1,-1]))
