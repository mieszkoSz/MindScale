source("C://Users//miesz//Desktop//Upwork//MindScale/functions.R")
envSetup()
source("C://Users//miesz//Desktop//Upwork//MindScale/functions.R")

#getwd()
HOUST <- read.csv("HOUST.csv")
UST10Y <- read.csv("UST10Y.csv")

temp <- HOUST$observation_date
temp2 <- HOUST$HOUST
HOUST <- HOUST %>% mutate(date = temp, HOUST = temp2, .keep = "none")
UST10Y <- UST10Y %>% mutate(date = UST10Y$period, UST10Y = UST10Y$value, .keep = "none")

df_joined <- list(HOUST,UST10Y) |> Reduce(\(x, y) inner_join(x, y, by = "date"), x = _)
variables <- simpRet(df_joined,c("HOUST","UST10Y"))
variables$UST10Y <- dplyr::lag(variables$UST10Y, n = 9)
variables <- variables[!is.na(variables)[,2],]

model <- lm(variables$HOUST ~ variables$UST10Y)
