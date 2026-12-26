a <- read.csv("annual.csv")
d <- read.csv("country_changes.csv")
s <- subset(d, age_shift==4)
u <- subset(a, year==2000)
v <- subset(a, year==2019)
stopifnot(!anyDuplicated(a[c("code","year")]), nrow(s)==29)
m <- merge(u,v,by="code",suffixes=c(".a",".b"))
stopifnot(all(m$age.b <= m$age.a),all(m$upper_years.a == m$upper_years.b),
          identical(m$roll.b > m$roll.a,m$expanded.a=="True"),sum(m$roll.b>m$roll.a)==18)
for (code in s$code) {
  f <- a[a$code==code,]
  at <- function(k,years) f[[k]][match(years,f$year)]
  pool <- function(year) {
    last <- year - at("lower_years",year) - seq_len(at("upper_years",year))
    sum(at("primary_grade_age",last)*at("primary_rate",last+4)/100)
  }
  expected <- 100*log(pool(2019)/pool(2000))
  got <- s$primary_pool_loggrowth[s$code==code]
  if (is.na(expected)) stopifnot(is.na(got)) else stopifnot(abs(expected-got)<1e-7)
}
z <- subset(s,expanded=="True" & !is.na(primary_pool_change))
stopifnot(nrow(z)==14,sum(z$primary_pool_change>0)==6,all(z$beyond_primary>0))
t <- subset(read.csv("timing.csv"),threshold==.1 & expanded=="True" & driver=="teachers")
stopifnot(setequal(t$code[t$order=="driver first"],c("ISL","KHM")),
          setequal(t$code[t$order=="pupils first"],c("GBR","URY")),
          setequal(t$code[t$order=="same year"],c("CUB","IDN")))
w <- subset(read.csv("windows.csv"),driver=="lower_roll")
w <- w[ave(w$year,w$code,FUN=length)>=2,]
stopifnot(nrow(w)==260,length(unique(w$code))==28)
X <- model.matrix(~factor(code)+factor(year)+age_gain,w)
r <- cor(qr.resid(qr(X), w$early),qr.resid(qr(X),w$later_pupils))
model <- subset(read.csv("timing_models.csv"),sample=="available" & !own_history & driver=="lower_roll" & direction=="driver then pupils")
stopifnot(abs(r-model$correlation)<1e-9)
cat("Confirmed the 29 and 18 systems, all primary-pool estimates, teacher sequence and lower-secondary timing result.\n")
