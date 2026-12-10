#!/usr/bin/env Rscript
# Vector-preserving canonical Figure 1 assembly.

suppressPackageStartupMessages({library(ggplot2);library(patchwork)})
script_file_arg<-grep("^--file=",commandArgs(FALSE),value=TRUE)
script_dir<-if(length(script_file_arg))dirname(normalizePath(sub("^--file=","",script_file_arg[1])))else getwd()
source(file.path(script_dir,"../../../plots/fig1_theme.R"))
args<-commandArgs(trailingOnly=TRUE)
get_arg<-function(flag,default=NULL){hit<-grep(paste0("^",flag,"="),args,value=TRUE);if(!length(hit))default else sub(paste0("^",flag,"="),"",hit[1])}
source_dir<-get_arg("--source-dir",NULL);outdir<-get_arg("--outdir",source_dir)
pairwise<-get_arg("--pairwise",NULL)
shuffled_pairwise<-get_arg("--shuffled-pairwise",NULL);shuffled_best<-get_arg("--shuffled-best",NULL)
if(is.null(source_dir)||is.null(outdir)||is.null(pairwise)||is.null(shuffled_pairwise)||is.null(shuffled_best))stop("Required: --source-dir= --outdir= --pairwise= --shuffled-pairwise= --shuffled-best=",call.=FALSE)
dir.create(outdir,recursive=TRUE,showWarnings=FALSE)
source_panel<-function(name,fun){env<-new.env(parent=globalenv());source(file.path(script_dir,name),local=env);if(!exists(fun,envir=env,inherits=FALSE))stop("Missing ",fun,call.=FALSE);get(fun,envir=env)}
pA<-source_panel("fig1a_overall_distribution_histogram.R","make_fig1a")(pairwise,shuffled_pairwise)
pB<-source_panel("fig1b_best_match_histogram.R","make_fig1b")(file.path(source_dir,"fig1_best_matches_by_plant_category.tsv"),shuffled_best)
pC<-source_panel("fig1c_best_match_categories.R","make_fig1c")(file.path(source_dir,"fig1_best_matches_by_plant_category.tsv"))
pD<-source_panel("fig1d_genomic_tracks.R","make_fig1d")(file.path(source_dir,"fig1d_track_values.tsv"))
panel_dir<-file.path(outdir,"panels");dir.create(panel_dir,recursive=TRUE,showWarnings=FALSE)
panel_names<-c("fig1a_all_pairs","fig1b_best_matches","fig1c_categories","fig1d_tracks")
panel_objects<-list(pA,pB,pC,pD)
save_vector_figure(pA,"Fig1a",panel_dir,89,58)
save_vector_figure(pB,"Fig1b",panel_dir,89,58)
save_vector_figure(pC,"Fig1c",panel_dir,89,86,preview_png=TRUE)
save_vector_figure(pD,"Fig1d",panel_dir,89,86)
pA<-pA+nature_panel_tag_theme();pB<-pB+nature_panel_tag_theme()
pC<-pC+nature_panel_tag_theme();pD<-wrap_elements(full=pD)+nature_panel_tag_theme()
figure<-(pA|pB)/(pC|pD)+plot_layout(widths=c(1,1),heights=c(.68,1))+
  plot_annotation(tag_levels="a")&
  theme(plot.tag=element_text(family=FONT_FAMILY,face="bold",size=LARGE_TEXT_SIZE),
        plot.margin=margin(7,5,4,7,unit="pt"),plot.background=element_rect(fill="white",color=NA))
save_vector_figure(figure,"Fig1",outdir,NATURE_DOUBLE_COLUMN_MM,158,
                   preview_png=TRUE,main_figure=TRUE)
message("Wrote canonical Figure 1 vector source to ",outdir)
