rm(list = ls())

library(ggplot2)
library(dplyr)
library(rstudioapi)

setwd(dirname(rstudioapi::getActiveDocumentContext()$path))

IMPRRf <- read.csv("./IMPPR.csv")
THREEFYTP10f <- read.csv("./THREEFYTP10.csv")
TIPETFf <- read.csv("./TIPETF.csv")
TIPS30Yf <- read.csv("./TIPS30Y.csv")

IMPRRdf <- cbind(IMPRRf$date,IMPRRf$implied_policy_rate_pct)
THREEFYTP10df <- cbind(THREEFYTP10f$observation_date,THREEFYTP10f$THREEFYTP10)
TIPETFdf <- cbind(TIPETFf$Date,TIPETFf$Close)

THREEFYTP10df <- as.data.frame(THREEFYTP10df)
IMPRRdf <- as.data.frame(IMPRRdf)
TIPETFdf <- as.data.frame(TIPETFdf)
TIPETFdf$V1 <- format(as.Date(TIPETFdf$V1, "%m/%d/%Y"), "%Y-%m-%d")

colnames(THREEFYTP10df) <- c("date","THREEFYTP10")
colnames(IMPRRdf) <- c("date","IMPPR")
colnames(TIPETFdf) <- c("date","TIPPRICE_PROXY")

#temp <- THREEFYTP10df$V1
#THREEFYTP10df <- THREEFYTP10df %>% mutate(date = temp)
#THREEFYTP10df <- THREEFYTP10df %>% mutate(V1 = NULL)

df_joined <- list(THREEFYTP10df, IMPRRdf, TIPETFdf) |> Reduce(\(x, y) inner_join(x, y, by = "date"), x = _)
write.csv(df_joined,file="./data_batch1.csv")