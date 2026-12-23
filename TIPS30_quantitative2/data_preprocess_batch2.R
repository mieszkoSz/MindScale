rm(list = ls())

library(ggplot2)
library(dplyr)
library(rstudioapi)
setwd(dirname(rstudioapi::getActiveDocumentContext()$path))

simpRet <- function(df,cols){
  n <- dim(df)[1]
  return((df[2:n,cols]/df[1:n-1,cols])-1)
}

BAMLC0A0CM <- read.csv("BAMLC0A0CM.csv")
GOVI10Y <- read.csv("GOVI10Y.csv")
TIPS10Y <- read.csv("TIPS10Y.csv")
temp1 <- TIPS10Y$period
temp2 <- TIPS10Y$value
TIPS10Ydf <- TIPS10Y %>% mutate(date = temp1, TIPS10Y = temp2, .keep = "none")
TIPS10Ydf <- subset(TIPS10Ydf, format(as.Date(date) + 1, "%d") == "01")

#Approximation for spread between Equity required return and Corporate bond required return
EqSpreadProxy <- 275.0 / 10000.0 #275 bps is the long term typical level (empirical)

#Cost of Equity capital proxy
#ROE <- GOVI10Y + BAMLC0A0CM + EqSpreadProxy

colnames(BAMLC0A0CM) <- c("date","BAMLC0A0CM")
colnames(GOVI10Y) <- c("date","GOVI10Y")
BAMLC0A0CM$date <- format(as.Date(BAMLC0A0CM$date), "%Y-%m") 
GOVI10Y$date <- format(as.Date(GOVI10Y$date), "%Y-%m")
TIPS10Ydf$date <- format(as.Date(TIPS10Ydf$date), "%Y-%m")
df_joined <- list(BAMLC0A0CM,GOVI10Y,TIPS10Ydf) |> Reduce(\(x, y) inner_join(x, y, by = "date"), x = _)

df_joined <- df_joined %>% mutate(ROE = df_joined$GOVI10Y + df_joined$BAMLC0A0CM + EqSpreadProxy)
variables <- simpRet(df_joined,c("ROE","TIPS10Y"))

model <- lm(variables$ROE ~ df_joined$TIPS10Y[2:24])

write.csv(df_joined,file="./data_batch2.csv")