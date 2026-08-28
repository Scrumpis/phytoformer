#!/usr/bin/env Rscript
suppressPackageStartupMessages({library(tidyverse); library(ggplot2)})
script_file_arg <- grep("^--file=", commandArgs(FALSE), value=TRUE)
script_dir <- if (length(script_file_arg)) dirname(normalizePath(sub("^--file=","",script_file_arg[1]))) else getwd()
source(file.path(script_dir,"fig1_theme.R"))
read_metrics <- function(infile) {if (tolower(tools::file_ext(infile)) %in% c("tsv","txt")) readr::read_tsv(infile,show_col_types=FALSE) else readr::read_csv(infile,show_col_types=FALSE)}
make_fig1a <- function(infile, expected_pairs=5313L*176L) {
 df<-read_metrics(infile); if (!"pearson" %in% names(df)) stop("Canonical pair table lacks pearson",call.=FALSE)
 values<-as.numeric(df$pearson); if(length(values)!=expected_pairs||any(!is.finite(values))) stop("Panel a requires exactly 935,088 finite canonical pairs",call.=FALSE)
 median_r<-median(values)
 ggplot(data.frame(pearson=values),aes(x=pearson))+geom_histogram(bins=120,color="white",linewidth=.08,fill="#3B6C8E")+
  annotate("segment",x=median_r,xend=median_r,y=-Inf,yend=Inf,linewidth=.8,linetype="42")+
  annotate("text",x=median_r,y=Inf,label=sprintf("median = %.3f",median_r),vjust=1.6,hjust=-.15,size=ANNOTATION_SIZE)+
  labs(x="Pearson's R",y="Comparisons")+theme_fig1()
}
if(sys.nframe()==0){args<-commandArgs(trailingOnly=TRUE);if(length(args)<1)stop("Usage: Rscript fig1a_overall_distribution_histogram.R pairwise_metrics.tsv [output_dir]");outdir<-ifelse(length(args)>=2,args[2],"fig1");dir.create(outdir,recursive=TRUE,showWarnings=FALSE);save_fig1(make_fig1a(args[1]),"fig1a_overall_pairwise_correlation_histogram",outdir,6.8,4.8)}
