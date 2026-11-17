#!/usr/bin/env Rscript
suppressPackageStartupMessages({library(ggplot2);library(readr);library(patchwork)})
script <- sub('^--file=', '', grep('^--file=',commandArgs(FALSE),value=TRUE)[1])
source(file.path(dirname(normalizePath(script)), '../../../plots/fig1_theme.R'))
a <- commandArgs(TRUE); stopifnot(length(a) %in% c(2,3)); styled <- length(a)==3 && a[3]=="--styled"
x <- read_tsv(a[1],show_col_types=FALSE); out <- a[2]
stopifnot(nrow(x)==176,all(x$delta_r>0),all(abs(x$delta_r-(x$finetuned_pearson-x$scratch_pearson))<1e-14))
x$assay <- factor(x$assay,levels=c('ATAC','CHIP','CAGE'))
# Existing Figure-2 revalidation assay palette (run_revalidation.py).
colors <- if(styled)c(ATAC='#009E73',CHIP='#6A51A3',CAGE='#A6761D')else c(ATAC='#3B6C8E',CHIP='#D989A6',CAGE='#f28e1c')
p <- ggplot(x,aes(scratch_pearson,finetuned_pearson)) +
  geom_abline(slope=1,intercept=0,colour='#737373',linetype='42',linewidth=line_pt(.6)) +
  geom_point(aes(colour=assay,shape=assay),size=1.05,stroke=0) +
  scale_colour_manual(values=colors,labels=c('ATAC-seq','ChIP-seq','CAGE'),name=NULL) +
  scale_shape_manual(values=if(styled)c(15,16,17)else c(16,16,17),labels=c('ATAC-seq','ChIP-seq','CAGE'),name=NULL) +
  scale_x_continuous(breaks=seq(.2,.9,.2),limits=c(.25,.9),expand=c(0,0)) +
  scale_y_continuous(breaks=seq(.2,.9,.2),limits=c(.25,.9),expand=c(0,0)) +
  coord_fixed() + labs(x=if(styled)expression("Scratch training Pearson’s "*italic(r))else expression('Scratch training: Pearson '*italic(r)),y=if(styled)expression("Fine-tuning Pearson’s "*italic(r))else expression('Fine-tuning: Pearson '*italic(r))) +
  annotate('text',x=.275,y=.875,label=sprintf('%d/176 improved\nmean Δr = %.3f',sum(x$delta_r>0),mean(x$delta_r)),hjust=0,vjust=1,family=FONT_FAMILY,size=text_pt(5),lineheight=1.2) +
  theme_fig1() + theme(legend.position=c(.73,.16),legend.background=element_blank(),legend.key.size=grid::unit(7,'pt'),legend.spacing.y=grid::unit(0,'pt'))
q <- ggplot(x,aes(delta_r)) +
  geom_histogram(breaks=seq(0,.4,.02),fill='#E18AAA',colour='white',linewidth=line_pt(.25)) +
  geom_vline(xintercept=0,colour='#4D4D4D',linewidth=line_pt(.6)) +
  geom_vline(xintercept=mean(x$delta_r),linetype='42',linewidth=line_pt(.6)) +
  annotate('text',x=mean(x$delta_r)+.012,y=Inf,label=sprintf('mean Δr = %.3f',mean(x$delta_r)),hjust=0,vjust=1.5,family=FONT_FAMILY,size=text_pt(5)) +
  scale_x_continuous(breaks=seq(0,.4,.1),limits=c(-.012,.4),expand=c(0,0)) +
  labs(x=if(styled)expression(Delta~"Pearson’s "*italic(r))else expression(Delta~'Pearson '*italic(r)),y='Track count') + theme_fig1() +
  theme(axis.line.x=element_blank(),aspect.ratio=1)
f <- (p + nature_panel_tag_theme() | q + nature_panel_tag_theme()) + plot_annotation(tag_levels='a') &
  theme(plot.tag=element_text(family=FONT_FAMILY,face='bold',size=7),plot.margin=margin(7,6,5,7,unit='pt'))
save_vector_figure(f,'Extended_Data_scratch_vs_fine_tuning',out,183,83,preview_png=TRUE)
writeLines(capture.output(sessionInfo()),file.path(out,'plotting_session.txt'))
