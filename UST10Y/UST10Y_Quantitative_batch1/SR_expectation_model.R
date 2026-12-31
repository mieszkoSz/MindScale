source("C://Users//miesz//Desktop//Upwork//MindScale/functions.R")
envSetup()
source("C://Users//miesz//Desktop//Upwork//MindScale/functions.R")

#getwd()
UST10Y <- read.csv("UST10Y.csv")
FEDTARMDLR <- read.csv("FEDTARMDLR.csv")

UST10Y <- UST10Y %>% mutate(date = UST10Y$period, UST10Y = UST10Y$value, .keep = "none")
temp <- FEDTARMDLR$observation_date
temp2 <- FEDTARMDLR$FEDTARMDLR
FEDTARMDLR <- FEDTARMDLR %>% mutate(date = temp, FEDTARMDLR = temp2, .keep = "none")

df_joined <- list(UST10Y,FEDTARMDLR) |> Reduce(\(x, y) inner_join(x, y, by = "date"), x = _)
variables <- simpRet(df_joined,c("UST10Y","FEDTARMDLR"))

model <- lm(variables$UST10Y ~ variables$FEDTARMDLR)