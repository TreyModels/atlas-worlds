# Independent replay of the primary fixed-grade contrast using the survey package.
# Reads the required local Stata/SAS fields via pyreadstat and an in-memory pipe.
library(survey)
options(survey.lonely.psu = "adjust")
args <- commandArgs(trailingOnly = TRUE)
root <- args[1]
python <- args[2]
dest <- dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value=TRUE)))
cells <- read.csv(file.path(dest, "design_cells.csv"))
local_est <- read.csv(file.path(dest, "design_contrasts.csv"))
fixed <- subset(cells, age_shift == 0 & definition %in% c("fixed", "fixed_pre_reform"))
waves <- unique(fixed[c("code", "wave", "strata_variable")])
estimates <- list()
for (i in seq_len(nrow(waves))) {
  wave <- waves[i, ]
  path <- list.files(root, paste0("^", wave$wave, "[.](DTA|SAS7BDAT)$"), recursive=TRUE, full.names=TRUE)
  stopifnot(length(path) == 1)
  py <- paste(
    "import sys,pyreadstat as r",
    "f=sys.argv[1]; read=r.read_dta if f.endswith('.DTA') else r.read_sas7bdat",
    "cols='hv103 hv105 hv270 hv108 hv005 hv021 hv022 hv023'.split()",
    "d,_=read(f,usecols=cols if f.endswith('.DTA') else [s.upper() for s in cols])",
    "d.columns=d.columns.str.lower(); d.to_csv(sys.stdout,index=False)", sep="\n")
  con <- pipe(paste(shQuote(python), "-c", shQuote(py), shQuote(path)), open="r")
  dat <- read.csv(con)
  close(con)
  dat <- subset(dat, hv005 > 0)
  dat$stratum <- dat[[wave$strata_variable]]
  sch <- fixed[fixed$wave == wave$wave, ]
  for (j in seq_len(nrow(sch))) {
    s <- sch[j,]
    q <- if (s$wealth == "poor") 1 else 5
    domain <- with(dat, hv103 == 1 & hv105 >= s$first_interview_age & hv105 <= s$first_interview_age+2 &
                  hv270 == q & hv108 >= 0 & hv108 <= 35)
    domain[is.na(domain)] <- FALSE
    key <- paste0(if (s$stage == "primary") "p" else "u", q)
    dat[[paste0("n",key)]] <- as.integer(domain & dat$hv108 >= s$finishing_grade)
    dat[[paste0("d",key)]] <- as.integer(domain)
  }
  d <- svydesign(~hv021, strata=~stratum, weights=~hv005, nest=TRUE, data=dat)
  tt <- svytotal(~np1+dp1+np5+dp5+nu1+du1+nu5+du5, d)
  v <- svycontrast(tt, quote(100*(np1/dp1-np5/dp5-nu1/du1+nu5/du5)))
  estimates[[i]] <- data.frame(code=wave$code, wave=wave$wave, estimate=coef(v)[1], se=SE(v)[1])
}
est <- do.call(rbind, estimates)
check <- do.call(rbind, lapply(split(est, est$code), function(g) {
  g <- g[order(g$wave),]
  data.frame(code=g$code[1], estimate_pp=diff(g$estimate), se_pp=sqrt(sum(g$se^2)))
}))
target <- subset(local_est, age_shift==0 & definition %in% c("fixed","fixed_pre_reform") & metric=="upper_minus_primary")
idx <- match(check$code,target$code)
stopifnot(max(abs(target$estimate_pp[idx]-check$estimate_pp)) < .00001,
          max(abs(target$se_pp[idx]-check$se_pp)) < .00001)
write.csv(check, file.path(dest,"design_validation.csv"), row.names=FALSE)
