# Independent replay of the two cohort limits and the administrative arithmetic.
b <- subset(read.csv("entry_bounds.csv"),age=="20--24" & start==2005 & end==2020)
p <- read.csv("cohort_input.csv")
p <- subset(p,age=="20--24" & education %in% c("Lower Secondary","Upper Secondary","Post Secondary"))
for (i in seq_len(nrow(b))) {
  g <- p[p$code==b$code[i],]
  limits <- function(y) {
    d <- subset(g,year==y)
    stopifnot(nrow(d)==6)
    c(sum(d$epop[d$education != "Lower Secondary"]),sum(d$epop))
  }
  l <- limits(2005)
  h <- limits(2020)
  stopifnot(abs(h[1]-l[2]-b$change_low_thousands[i])<1e-7,
            abs(h[2]-l[1]-b$change_high_thousands[i])<1e-7)
}
s <- read.csv("scorecard.csv")
e <- s[s$expanded=="True",]
n <- s[s$expanded=="False",]
stopifnot(nrow(e)==18,nrow(n)==11,sum(e$entry_count_evidence=="increase required")==6,
          sum(n$entry_count_evidence=="decrease required")==5,
          setequal(e$code[which(e$low_thousands_2pp_stress>0)],c("PER","MAR")),
          abs(median(na.omit(e$completion_change_pp))-14.03)<.01,
          abs(median(na.omit(n$completion_change_pp))-9)<.01)
w <- read.csv("admissions_stock.csv")
stopifnot(all(abs(w$roll-w$entry-w$other_enrolled)<1e-6))
r <- read.csv("repeat_input.csv")
for(code in c("CHL","GRC","KOR")) {
  d <- reshape(r[r$code==code,c("year","measure","count")],idvar="year",timevar="measure",direction="wide")
  v <- with(d,100*count.RPTR/count.ENRL)
  change <- v[d$year==2019]-v[d$year==2015]
  stopifnot(abs(change-s$general_repeat_change_pp[s$code==code])<1e-5)
}
cat("Confirmed the roster, cohort bounds, admissions identity, repetition changes and completion medians.\n")
