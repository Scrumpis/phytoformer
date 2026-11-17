#!/usr/bin/env Rscript
suppressPackageStartupMessages({library(tidyverse); library(ggplot2)})
script_file_arg <- grep("^--file=", commandArgs(FALSE), value=TRUE)
script_dir <- if (length(script_file_arg)) dirname(normalizePath(sub("^--file=","",script_file_arg[1]))) else getwd()
source(file.path(script_dir,"../../../plots/fig1_theme.R"))
read_metrics <- function(infile) {if (tolower(tools::file_ext(infile)) %in% c("tsv","txt")) readr::read_tsv(infile,show_col_types=FALSE) else readr::read_csv(infile,show_col_types=FALSE)}
make_fig1a <- function(infile, shuffled_file, expected_pairs=5313L*176L) {
 df<-read_metrics(infile); shuffled<-read_metrics(shuffled_file); if (!"pearson" %in% names(df)||!"pearson"%in%names(shuffled)) stop("Canonical pair table lacks pearson",call.=FALSE)
 values<-as.numeric(df$pearson); null_values<-as.numeric(shuffled$pearson); if(length(values)!=expected_pairs||length(null_values)!=expected_pairs||any(!is.finite(values))||any(!is.finite(null_values))) stop("Panel a requires paired complete finite observed and shuffled tables",call.=FALSE)
 median_r<-median(values)
 breaks<-seq(min(c(values,null_values)),max(c(values,null_values)),length.out=121)
 ggplot()+geom_histogram(data=data.frame(pearson=null_values),aes(x=pearson,fill="Shuffled"),breaks=breaks,color="white",linewidth=line_pt(STROKE_HAIRLINE_PT),alpha=.72)+geom_histogram(data=data.frame(pearson=values),aes(x=pearson,fill="Observed"),breaks=breaks,color="white",linewidth=line_pt(STROKE_HAIRLINE_PT),alpha=.90)+
  annotate("segment",x=median_r,xend=median_r,y=-Inf,yend=Inf,linewidth=line_pt(STROKE_STANDARD_PT),linetype="42")+
  annotate("text",x=median_r,y=Inf,label=sprintf("median = %.3f",median_r),vjust=1.6,hjust=-.15,size=text_pt(ANNOTATION_SIZE),family=FONT_FAMILY)+
  scale_fill_manual(values=c("Observed"="#3B6C8E","Shuffled"="#C9C9C9"),breaks=c("Observed","Shuffled"),name=NULL)+guides(fill=guide_legend(direction="vertical",override.aes=list(color=NA,alpha=1)))+labs(x=expression(Pearson*"’s "*italic(r)),y="All comparisons")+theme_fig1()+theme(legend.position="inside",legend.position.inside=c(.80,.77),legend.direction="vertical",legend.background=element_blank(),legend.key=element_blank(),legend.key.width=unit(6,"pt"),legend.key.height=unit(4,"pt"),legend.text=element_text(size=ANNOTATION_SIZE,family=FONT_FAMILY),legend.spacing.x=unit(1,"pt"),legend.key.spacing.y=unit(4,"pt"),plot.margin=margin(5,6,4,5,unit="pt"))
}
if(sys.nframe()==0){args<-commandArgs(trailingOnly=TRUE);if(length(args)<2)stop("Usage: Rscript fig1a_overall_distribution_histogram.R observed.tsv shuffled.tsv [output_dir]");outdir<-ifelse(length(args)>=3,args[3],"fig1");dir.create(outdir,recursive=TRUE,showWarnings=FALSE);save_fig1(make_fig1a(args[1],args[2]),"fig1a_overall_pairwise_correlation_histogram",outdir,6.8,4.8)}
