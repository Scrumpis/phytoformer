suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'fig1_theme.R'))
make_fig1c<-function(infile){
 root<-dirname(dirname(infile));d<-read_tsv(file.path(root,'plotted_quantile_and_raw_dots.tsv'),show_col_types=FALSE)
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone\nn = 56','H2A.Z\nn = 11','Accessibility\nn = 64','Repressive histone\nn = 41','Transcription\nn = 3')
 colors<-setNames(c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989'),cats)
 d$color<-ifelse(d$distribution=='Shuffled','#BFBFBF',ifelse(d$distribution=='All comparisons','#3B6C8E',colors[d$category]))
 d$size<-1.3
 # Plot-only fixed strip coordinates; the copied data table remains byte-identical.
 d$y<-6-match(d$category,cats)+c(.14,0,-.14)[match(d$distribution,c('Shuffled','All comparisons','Best matches'))]
 d$alpha<-ifelse(d$distribution=='Shuffled',.35,ifelse(d$distribution=='All comparisons',.45,.9))
 p<-ggplot(d,aes(x=x,y=y))+geom_vline(xintercept=0,color='grey90',linewidth=line_pt(.25))+
 geom_point(aes(color=color,size=size,alpha=alpha),shape=16,stroke=0,show.legend=FALSE)+
 scale_color_identity()+scale_size_identity()+scale_alpha_identity()+
 scale_x_continuous(limits=c(-.31132372061993535,.4464371406719249),breaks=seq(-.2,.4,.1),expand=c(0,0))+
 scale_y_continuous(breaks=5:1,labels=labels,limits=c(.6,5.4),expand=c(0,0))+
 labs(x=expression(Pearson*'’s '*italic(r)),y=NULL,subtitle='Top to bottom: Shuffled / All comparisons / Best matches')+theme_fig1()+
 theme(panel.grid=element_blank(),axis.line.y=element_blank(),axis.ticks.y=element_blank(),axis.text.y=element_text(size=5,hjust=.5,lineheight=.95),plot.subtitle=element_text(size=5,hjust=.5),legend.position='none',plot.margin=margin(4,5,7,5,unit='pt'))
 built<-ggplot_build(p);lim<-built$layout$panel_params[[1]]$x.range
 stopifnot(length(built$layout$panel_params)==1,nrow(built$data[[2]])==1175,all(is.finite(built$data[[2]]$x)))
 write_tsv(d,file.path(root,'rendered_dot_coordinates.tsv'))
 strip_qc<-d%>%group_by(category,distribution)%>%summarise(n=n(),y_levels=n_distinct(y),y=first(y),.groups='drop')
 stopifnot(nrow(strip_qc)==15,all(strip_qc$y_levels==1))
 write_tsv(strip_qc,file.path(root,'fixed_strip_qc.tsv'))
 write_tsv(data.frame(xmin=lim[1],xmax=lim[2],dots=nrow(built$data[[2]])),file.path(root,'axis_and_dot_qc.tsv'))
 write_tsv(read_tsv(file.path(root,'distribution_statistics.tsv'),show_col_types=FALSE),file.path(root,'density_qc.tsv'))
 p
}
