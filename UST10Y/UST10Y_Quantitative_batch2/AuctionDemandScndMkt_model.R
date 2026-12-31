source("C://Users//miesz//Desktop//Upwork//MindScale/functions.R")
envSetup()
source("C://Users//miesz//Desktop//Upwork//MindScale/functions.R")

#getwd()
SCNDMKT1Y <- read.csv("SCNDMKT1Y.csv")
AHIGHISS1Y <- read.csv("AHIGHISS1Y.csv")
AHIGH1Y <- read.csv("AHIGH1Y.csv")
AAVG1Y <- read.csv("AAVG1Y.csv")

SCNDMKT1Y <- SCNDMKT1Y %>% mutate(date = SCNDMKT1Y$observation_date, SCNDMKT1Y = SCNDMKT1Y$DTB1YR, .keep = "none")
#temp <- FEDTARMDLR$observation_date
#temp2 <- FEDTARMDLR$FEDTARMDLR
AHIGHISS1Y <- AHIGHISS1Y %>% mutate(date = AHIGHISS1Y$observation_date, AHIGHISS1Y = AHIGHISS1Y$WTB1YA, .keep = "none")
AHIGH1Y <- AHIGH1Y %>% mutate(date = AHIGH1Y$observation_date, AHIGH1Y = AHIGH1Y$H0RIFSGFPAY01NB, .keep = "none")
AAVG1Y <- AAVG1Y %>% mutate(date = AAVG1Y$observation_date, AAVG1Y = AAVG1Y$TB1YA, .keep = "none")

AHIGHISS1Y <- AHIGHISS1Y[!is.na(AHIGHISS1Y)[,2],]
temp <- gsub("-[0-9]{2}$", "-01", AHIGHISS1Y$date)
AHIGHISS1Y <- AHIGHISS1Y %>% mutate(date = temp)

df_joined <- list(SCNDMKT1Y,AHIGHISS1Y,AAVG1Y) |> Reduce(\(x, y) inner_join(x, y, by = "date"), x = _)
variables <- simpRet(df_joined,c("UST10Y","FEDTARMDLR"))

model <- lm(variables$UST10Y ~ variables$FEDTARMDLR)