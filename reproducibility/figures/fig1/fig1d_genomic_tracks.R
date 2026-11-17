#!/usr/bin/env Rscript
suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep("^--file=",commandArgs(FALSE),value=TRUE)
script_dir<-if(length(script_file_arg))dirname(normalizePath(sub("^--file=","",script_file_arg[1])))else getwd()
source(file.path(script_dir,"../../../plots/fig1_theme.R"))
track_polygon<-function(dat){dat<-arrange(dat,start,end);tibble(x=c(dat$start[1],as.vector(rbind(dat$start,dat$end)),dat$end[nrow(dat)]),y=c(0,as.vector(rbind(dat$score_plot,dat$score_plot)),0))}
observed_name<-function(description){fields<-strsplit(description,":",fixed=TRUE)[[1]];if(toupper(fields[1])=="CHIP"&&length(fields)>=2){mark<-fields[2];if(toupper(mark)=="H2AZ")mark<-"H2A.Z";return(mark)};toupper(fields[1])}
make_fig1d<-function(infile){
 dat<-readr::read_tsv(infile,show_col_types=FALSE)
 required<-c("example_order","role","signal_type","human_description","plant_description","start","end","score","display_pearson","region_start","region_end")
 if(!all(required%in%names(dat))||n_distinct(dat$signal_type)!=4||any(!is.finite(dat$score)))stop("Panel d requires one prediction and three observed tracks",call.=FALSE)
 meta<-dat%>%distinct(example_order,role,signal_type,human_description,plant_description,display_pearson,chromosome,region_start,region_end)
 if(n_distinct(meta$region_start)!=1||n_distinct(meta$region_end)!=1||unique(meta$region_end)-unique(meta$region_start)!=25000)stop("Panel d tracks must share one exact 25-kb window",call.=FALSE)
 levels<-c("zero_shot","observed_high","observed_intermediate","observed_near_zero")
 dat<-dat%>%mutate(signal_type=factor(signal_type,levels=levels))%>%group_by(signal_type)%>%mutate(cap=quantile(score,.995),score_plot=pmin(score,cap)/if_else(cap>0,cap,1))%>%ungroup()
 polys<-dat%>%group_by(signal_type)%>%group_modify(~track_polygon(.x))%>%ungroup()%>%mutate(signal_type=factor(signal_type,levels=levels))
 prediction<-filter(meta,signal_type=="zero_shot")
 observed<-filter(meta,signal_type!="zero_shot")%>%mutate(assay=map_chr(plant_description,observed_name),label=sprintf("'Measured %s'~~italic(r)==%.2f",assay,display_pearson))
 source_assay<-toupper(sub(":.*$","",prediction$human_description));if(source_assay=="DNASE")source_assay<-"DNase"
 labels<-bind_rows(tibble(signal_type="zero_shot",label=sprintf("'Zero-shot %s'",source_assay)),select(observed,signal_type,label))%>%mutate(signal_type=factor(signal_type,levels=levels))
 start<-unique(meta$region_start);end<-unique(meta$region_end);chrom<-unique(meta$chromosome);midpoint<-mean(c(start,end))
 ggplot()+geom_polygon(data=polys,aes(x=x,y=y,group=signal_type,fill=signal_type),colour=NA,linewidth=0)+geom_hline(yintercept=0,linewidth=line_pt(STROKE_AXIS_PT),colour="black")+geom_text(data=labels,aes(x=midpoint,y=1.13,label=label),parse=TRUE,hjust=.5,vjust=.5,size=text_pt(ANNOTATION_SIZE),family=FONT_FAMILY)+facet_grid(signal_type~.,scales="free_y")+scale_fill_manual(values=c(zero_shot="#3B6C8E",observed_high="#F28E1C",observed_intermediate="#F28E1C",observed_near_zero="#F28E1C"),guide="none")+scale_x_continuous(limits=c(start,end),breaks=midpoint,labels=sprintf("%.3f",midpoint/1e6),expand=c(0,0))+scale_y_continuous(limits=c(0,1.20),expand=c(0,0))+labs(x=sprintf("%s:%.3f–%.3f Mb",chrom,start/1e6,end/1e6),y=NULL)+theme_fig1()+theme(strip.text=element_blank(),strip.background=element_blank(),axis.title.y=element_blank(),axis.line.y=element_blank(),axis.text.y=element_blank(),axis.ticks.y=element_blank(),panel.spacing.y=grid::unit(3,"pt"),plot.margin=margin(3,3,3,3,unit="pt"))+coord_cartesian(clip="off")
}
if(sys.nframe()==0){args<-commandArgs(trailingOnly=TRUE);if(length(args)<1)stop("Usage: Rscript fig1d_genomic_tracks.R fig1d_track_values.tsv [output_dir]");outdir<-ifelse(length(args)>=2,args[2],"fig1");dir.create(outdir,recursive=TRUE,showWarnings=FALSE);save_fig1(make_fig1d(args[1]),"fig1d_human_zeroshot_athaliana_tracks",outdir,7.2,3.2)}
