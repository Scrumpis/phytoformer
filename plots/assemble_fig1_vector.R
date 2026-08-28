#!/usr/bin/env Rscript
# Vector-preserving canonical Figure 1 assembly.

suppressPackageStartupMessages({library(ggplot2);library(patchwork)})
script_file_arg<-grep("^--file=",commandArgs(FALSE),value=TRUE)
script_dir<-if(length(script_file_arg))dirname(normalizePath(sub("^--file=","",script_file_arg[1])))else getwd()
source(file.path(script_dir,"fig1_theme.R"))
args<-commandArgs(trailingOnly=TRUE)
get_arg<-function(flag,default=NULL){hit<-grep(paste0("^",flag,"="),args,value=TRUE);if(!length(hit))default else sub(paste0("^",flag,"="),"",hit[1])}
source_dir<-get_arg("--source-dir",NULL);outdir<-get_arg("--outdir",source_dir)
pairwise<-get_arg("--pairwise",NULL)
if(is.null(source_dir)||is.null(outdir)||is.null(pairwise))stop("Required: --source-dir= --outdir= --pairwise=",call.=FALSE)
dir.create(outdir,recursive=TRUE,showWarnings=FALSE)
source_panel<-function(name,fun){env<-new.env(parent=globalenv());source(file.path(script_dir,name),local=env);if(!exists(fun,envir=env,inherits=FALSE))stop("Missing ",fun,call.=FALSE);get(fun,envir=env)}
pA<-source_panel("fig1a_overall_distribution_histogram.R","make_fig1a")(pairwise)
pB<-source_panel("fig1b_best_match_histogram.R","make_fig1b")(file.path(source_dir,"fig1_best_matches_by_plant_category.tsv"))
pC<-source_panel("fig1c_best_match_categories.R","make_fig1c")(file.path(source_dir,"fig1_best_matches_by_plant_category.tsv"))
pD<-source_panel("fig1d_genomic_tracks.R","make_fig1d")(file.path(source_dir,"fig1d_track_values.tsv"))
panel_dir<-file.path(outdir,"panels");dir.create(panel_dir,recursive=TRUE,showWarnings=FALSE)
panel_names<-c("fig1a_all_pairs","fig1b_best_matches","fig1c_categories","fig1d_tracks")
panel_objects<-list(pA,pB,pC,pD)
for(i in seq_along(panel_objects)){
 ggsave(file.path(panel_dir,paste0(panel_names[i],".pdf")),panel_objects[[i]],width=6.8,height=4.8,units="in",device=cairo_pdf)
 ggsave(file.path(panel_dir,paste0(panel_names[i],".png")),panel_objects[[i]],width=6.8,height=4.8,units="in",dpi=FIG1_DPI)
}
figure<-(wrap_elements(full=pA)|wrap_elements(full=pB))/
  (wrap_elements(full=pC)|wrap_elements(full=pD))+
  plot_layout(widths=c(1,1),heights=c(1,1))+
  plot_annotation(tag_levels="a",tag_suffix=".")&
  theme(plot.tag=element_text(family=FONT_FAMILY,face="bold",size=14),
        plot.tag.position=c(.005,.995),plot.margin=margin(14,4,4,14),
        plot.background=element_rect(fill="white",color=NA))
width_in<-180/25.4;height_in<-190/25.4
ggsave(file.path(outdir,"figure1_canonical.pdf"),figure,width=width_in,height=height_in,units="in",device=cairo_pdf)
# Use the base SVG device supplied by R. The plotting image intentionally pins
# older systemfonts for showtext, whereas its installed svglite expects a newer
# systemfonts ABI.
ggsave(file.path(outdir,"figure1_canonical.svg"),figure,width=width_in,height=height_in,units="in",device=grDevices::svg)
ggsave(file.path(outdir,"figure1_canonical.png"),figure,width=width_in,height=height_in,units="in",dpi=FIG1_DPI)
message("Wrote canonical Figure 1 PDF, SVG, and PNG to ",outdir)
