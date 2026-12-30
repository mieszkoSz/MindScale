rm(list = ls())

library(ggplot2)
library(dplyr)
library(rstudioapi)

setwd(dirname(rstudioapi::getActiveDocumentContext()$path))

simpRet <- function(df,cols){
  n <- dim(df)[1]
  return((df[2:n,cols]/df[1:n-1,cols])-1)
}

REPO <- read.csv("REPO.csv")
TIPS5Y <- read.csv("TIPS5Y.csv")
TIPS10Y <- read.csv("TIPS10Y.csv")
TIPS30Y <- read.csv("TIPS30Y.csv")

REPO <- REPO %>% mutate(date = REPO$period, REPO = REPO$value, .keep = "none")
TIPS5Y <- TIPS5Y %>% mutate(date = TIPS5Y$period, TIPS5Y = TIPS5Y$value, .keep = "none")
TIPS10Y <- TIPS10Y %>% mutate(date = TIPS10Y$period, TIPS10Y = TIPS10Y$value, .keep = "none")
TIPS30Y <- TIPS30Y %>% mutate(date = TIPS30Y$period, TIPS30Y = TIPS30Y$value, .keep = "none")

df_joined <- list(REPO,TIPS5Y,TIPS10Y,TIPS30Y) |> Reduce(\(x, y) inner_join(x, y, by = "date"), x = _)

variables <- simpRet(df_joined,c("REPO","TIPS5Y","TIPS10Y","TIPS30Y"))
m1<-lm(variables$TIPS5Y ~ variables$REPO)
m2<-lm(variables$TIPS10Y ~ variables$REPO)
m3<-lm(variables$TIPS30Y ~ variables$REPO)
