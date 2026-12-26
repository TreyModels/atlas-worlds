args <- commandArgs(trailingOnly=TRUE)
load(file.path(args[1], "past_epop.rda"))
df <- as.data.frame(past_epop)
keep <- df$age == "20--24" & df$year %in% c(2005, 2020) &
        df$education %in% c("No Education", "Incomplete Primary", "Primary",
                            "Lower Secondary", "Upper Secondary", "Post Secondary")
write.csv(df[keep, ], file.path(args[2], "attainment.csv"), row.names=FALSE)
write.csv(unique(df[c("country_code","name")]), file.path(args[2],"universe.csv"), row.names=FALSE)
