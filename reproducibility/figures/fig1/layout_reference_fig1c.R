suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'../../../plots/fig1_theme.R'))
make_fig1c<-function(infile){
 b<-read_tsv(infile,show_col_types=FALSE)
 src<-dirname(infile)
 o<-read_tsv(file.path(src,'fig1_pairwise_metrics.tsv'),show_col_types=FALSE)
 z<-read_tsv(file.path(src,'fig1_shuffled_pairwise_metrics.tsv'),show_col_types=FALSE)
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone\n(n = 56)','H2A.Z\n(n = 11)','Accessibility\n(n = 64)','Repressive histone\n(n = 41)','Transcription\n(n = 3)')
 cols<-c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989')
 polys<-list();meds<-list();points<-list();diagnostics<-list();k<-0
 types<-c('Shuffled null','Total observed','Best hits')
 for(i in seq_along(cats)){
  ix<-b$plant_target_index[b$plant_category==cats[i]]
  vals<-list(z$pearson[z$targ_idx%in%ix],o$pearson[o$targ_idx%in%ix],b$best_pearson[b$plant_category==cats[i]])
  stopifnot(length(vals[[1]])==length(ix)*5313,length(vals[[2]])==length(ix)*5313)
  for(j in 1:3){
   k<-k+1;v<-vals[[j]];x<-i+c(-.26,0,.26)[j]
   color<-if(j==1)'#AAAAAA' else if(j==2)'#3B6C8E' else cols[i]
   meds[[k]]<-data.frame(x=x-.075,xend=x+.075,y=median(v))
   if(length(v)>3){
    # Full data, common absolute bandwidth, support trimmed to actual extrema.
    d<-density(v,bw=.008,n=1024,from=min(v),to=max(v))
    w<-d$y/max(d$y)*.115
    polys[[k]]<-data.frame(x=c(x-w,rev(x+w)),y=c(d$x,rev(d$x)),group=k,fill=color)
    diagnostics[[k]]<-data.frame(category=cats[i],distribution=types[j],n=length(v),bandwidth=.008,min=min(v),max=max(v),median=median(v))
   }else{points[[k]]<-data.frame(x=x,y=v,fill=color)}
  }
 }
 write_tsv(bind_rows(diagnostics),file.path(dirname(src),'density_qc.tsv'))
 p<-ggplot()+geom_hline(yintercept=0,color='grey65',linewidth=line_pt(.25))+
 geom_polygon(data=bind_rows(polys),aes(x=x,y=y,group=group,fill=fill),color='grey30',linewidth=line_pt(.3),alpha=.85)+
 geom_segment(data=bind_rows(meds),aes(x=x,xend=xend,y=y,yend=y),linewidth=line_pt(.6))+
 geom_point(data=bind_rows(points),aes(x=x,y=y,fill=fill),shape=21,size=1.15,stroke=.15)+
 scale_fill_identity()+scale_x_continuous(breaks=1:5,labels=labels,limits=c(.5,5.5),expand=c(0,0))+
 scale_y_continuous(breaks=seq(-.2,.4,.1))+
 labs(x=NULL,y=expression(Pearson*'’s '*italic(r)),subtitle='Shuffled null     Total observed     Best hits',caption='Left → right within category; equal-width densities\nNull / total: n × 5,313 pairs; best hits: n tracks')+
 theme_fig1()+theme(panel.grid=element_blank(),axis.ticks.x=element_blank(),axis.line.x=element_blank(),axis.text.x=element_text(size=5,lineheight=.9),plot.subtitle=element_text(size=5,hjust=.5),plot.caption=element_text(size=5,hjust=0),plot.margin=margin(4,5,7,5,unit='pt'))
 p
}
