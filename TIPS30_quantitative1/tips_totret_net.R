rm(list = ls())

library(ggplot2)
library(dplyr)
library(rstudioapi)

setwd(dirname(rstudioapi::getActiveDocumentContext()$path))
simpRet <- function(df,cols){
  n <- dim(df)[1]
  return((df[2:n,cols]/df[1:n-1,cols])-1)
}

BBGTIPS <- read.csv("BBGTIPS.csv")
BBGTIPS$BBGTIPS <- as.numeric(as.matrix(BBGTIPS$BBGTIPS))
TIPS5Y <- read.csv("TIPS5Y.csv")
temp1 <- TIPS5Y$period
temp2 <- TIPS5Y$value
TIPS5Ydf <- TIPS5Y %>% mutate(date = temp1, TIPS5Y = temp2, .keep = "none")
TIPS5Ydf <- subset(TIPS5Ydf, format(as.Date(date) + 1, "%d") == "01")
BBGTIPS[2:58,]$BBGTIPS <- simpRet(BBGTIPS,c("BBGTIPS"))
BBGTIPS <- BBGTIPS[2:58,]

yield_to_price_return <- function(yields, mod_duration, convexity = 0){
  dy <- diff(yields)
  d_prev <- mod_duration
  c_prev <- convexity
  
  r_price <- -d_prev * dy + 0.5*c_prev *dy^2
  return(c(NA_real_, r_price))
}

TIPS5Ydf$TIPS5Y <- yield_to_price_return(TIPS5Ydf$TIPS5Y, 4.5, 27) / 100.0

write.csv(BBGTIPS,"_BBGTIPS.csv")
write.csv(TIPS5Ydf,"_TIPS5Ydf.csv")