suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'fig1_theme.R'))
make_fig1c<-function(infile){
 root<-dirname(dirname(infile))
 d<-read_tsv(file.path(root,'plotted_dots.tsv'),show_col_types=FALSE)
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone (n = 56)','H2A.Z (n = 11)','Accessibility (n = 64)','Repressive histone (n = 41)','Transcription (n = 3)')
 colors<-setNames(c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989'),cats)
 d$color<-ifelse(d$distribution=='Shuffled','#BFBFBF',ifelse(d$distribution=='All comparisons','#3B6C8E',colors[d$category]))
 # Every mark uses a circle of identical size. Opacity is an explicit fractional dot.
 p<-ggplot(d,aes(x=x,y=y))+geom_vline(xintercept=0,color='grey88',linewidth=line_pt(.25))+
 geom_point(aes(color=color,alpha=alpha),shape=16,size=.45,stroke=0,show.legend=FALSE)+
 scale_color_identity()+scale_alpha_identity()+
 scale_x_continuous(limits=c(-.31132372061993535,.4464371406719249),breaks=seq(-.2,.4,.1),expand=c(0,0))+
 scale_y_continuous(breaks=(5:1)+.34,labels=labels,limits=c(.85,5.92),expand=c(0,0))+
 labs(x=expression(Pearson*'’s '*italic(r)),y=NULL,subtitle='Top to bottom: Shuffled / All comparisons / Best matches')+theme_fig1()+
 theme(panel.grid=element_blank(),axis.line.y=element_blank(),axis.ticks.y=element_blank(),axis.text.y=element_text(size=5),plot.subtitle=element_text(size=5,hjust=.5),legend.position='none',plot.margin=margin(4,5,7,5,unit='pt'))
 write_tsv(read_tsv(file.path(root,'distribution_statistics.tsv'),show_col_types=FALSE),file.path(root,'density_qc.tsv'))
 p
}
