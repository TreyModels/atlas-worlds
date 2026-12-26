# Base-R cross-check of the country balances and within-occupation estimates.
cells <- read.csv(gzfile("floor_formal_cells.csv.gz"))
select <- read.csv("floor_selected.csv")
results <- read.csv("floor_results.csv")
near <- function(a,b) stopifnot(abs(a-b)<1e-6)
for (stage in c("secondary","tertiary")){
    group <- select[select$rule=="main" & select$stage==stage,]
    stopifnot(!anyDuplicated(group$code))
    for (i in seq_len(nrow(group))){
        r <- group[i,]
        c <- cells[cells$code==r$code & cells$source==r$source &
                   cells$method=="subtraction" & cells$classification=="ISCO08",]
        occ <- strsplit(r$occupations," ",fixed=TRUE)[[1]]
        a <- c[c$year==r$start,]; b <- c[c$year==r$end,]
        near(100*(b$TOTAL[b$occupation=="TOTAL"]/a$TOTAL[a$occupation=="TOTAL"]-1), r$growth)
        stopifnot(abs(r$growth)<=5)
        a <- a[match(occ,a$occupation),]; b <- b[match(occ,b$occupation),]
        gain <- if (stage=="secondary"){
            (b$ADV+b$INT)/b$TOTAL-(a$ADV+a$INT)/a$TOTAL
        } else b$ADV/b$TOTAL-a$ADV/a$TOTAL
        near(weighted.mean(gain,a$TOTAL)*100,r$worker_change)
        near(r[[paste0(stage,"8")]]-r[[paste0(stage,"5")]],r$school_change)
    }
    if(nrow(group)>=6){
        ref <- results[results$rule=="main" & results$stage==stage & results$outcome=="school_change",]
        near(coef(lm(school_change~worker_change,data=group))[2],ref$slope)
    }
}
cat("Verified country-specific formal employment changes, fixed-occupation composition and subsequent schooling in the main samples.\n")
