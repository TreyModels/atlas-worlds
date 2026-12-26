args <- commandArgs(trailingOnly = TRUE)
load(file.path(args[1], "vdem.RData"))
keep <- vdem[!is.na(vdem$v2canuni), c("country_text_id", "country_name", "year", "v2canuni")]
write.csv(keep, file.path(args[1], "universities.csv"), row.names = FALSE)
