suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'fig1_theme.R'))
make_fig1c<-function(infile){
 b<-read_tsv(infile,show_col_types=FALSE);src<-dirname(infile)
 o<-read_tsv(file.path(src,'fig1_pairwise_metrics.tsv'),show_col_types=FALSE)
 z<-read_tsv(file.path(src,'fig1_shuffled_pairwise_metrics.tsv'),show_col_types=FALSE)
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone (n = 56)','H2A.Z (n = 11)','Accessibility (n = 64)','Repressive histone (n = 41)','Transcription (n = 3)')
 cols<-c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989')
 types<-c('Shuffled','All comparisons','Best matches')
 polys<-list();qc<-list();meds<-list();ticks<-list();k<-0
 for(i in 1:5){
  ix<-b$plant_target_index[b$plant_category==cats[i]]
  vals<-list(z$pearson[z$targ_idx%in%ix],o$pearson[o$targ_idx%in%ix],b$best_pearson[b$plant_category==cats[i]])
  stopifnot(length(ix)==c(56,11,64,41,3)[i])
  for(j in 1:3){
   k<-k+1;v<-vals[[j]];stopifnot(length(v)==length(ix)*ifelse(j<3,5313,1),all(is.finite(v)))
   color<-c('#C9C9C9','#3B6C8E',cols[i])[j]
   kde<-!(i==5&&j==3)
   qc[[k]]<-data.frame(category=cats[i],distribution=types[j],n=length(v),median=median(v),min=min(v),max=max(v),kde=kde)
   meds[[k]]<-data.frame(category=cats[i],distribution=types[j],x=median(v),y=0,yend=if(kde).32 else .15)
   if(kde){
    d<-density(v,bw=.008,n=1024,from=min(v),to=max(v));h<-d$y/max(d$y)
    polys[[k]]<-data.frame(category=cats[i],distribution=types[j],x=c(d$x,rev(d$x)),y=c(h,rep(0,length(h))),fill=color,group=k)
   }else{
    ticks[[k]]<-data.frame(category=cats[i],distribution=types[j],x=v,y=c(.27,.49,.71),yend=c(.42,.64,.86),fill=color)
   }
  }
 }
 factorize<-function(d){d$category<-factor(d$category,levels=cats);d$distribution<-factor(d$distribution,levels=types);d}
 poly<-factorize(bind_rows(polys));med<-factorize(bind_rows(meds));tick<-factorize(bind_rows(ticks));q<-bind_rows(qc)
 xr<-range(q$min,q$max)
 p<-ggplot()+geom_polygon(data=poly,aes(x=x,y=y,group=group,fill=fill),color=NA,alpha=.85,show.legend=FALSE)+
 geom_segment(data=med,aes(x=x,xend=x,y=y,yend=yend),linewidth=line_pt(.6),color='black')+
 geom_segment(data=tick,aes(x=x,xend=x,y=y,yend=yend,color=fill),linewidth=line_pt(.6),show.legend=FALSE)+
 facet_grid(category~distribution,scales='fixed',switch='y',labeller=labeller(category=setNames(labels,cats)))+
 scale_fill_identity()+scale_color_identity()+
 scale_x_continuous(limits=xr,breaks=c(-.2,0,.4),labels=c('−0.2','0','0.4'),expand=expansion(mult=.05))+
 scale_y_continuous(limits=c(0,1.15),breaks=NULL,expand=c(0,0))+
 labs(x=expression(Pearson*'’s '*italic(r)),y=NULL)+theme_fig1()+
 theme(panel.grid=element_blank(),axis.line.y=element_blank(),axis.ticks.y=element_blank(),axis.line.x=element_line(linewidth=line_pt(.25)),axis.ticks.x=element_line(linewidth=line_pt(.25)),axis.ticks.length=unit(1.5,'pt'),legend.position='none',strip.background=element_blank(),strip.placement='outside',strip.text.y.left=element_text(angle=0,size=5,hjust=1),strip.text.x=element_text(size=5),panel.spacing.x=unit(4,'pt'),panel.spacing.y=unit(7,'pt'),plot.margin=margin(4,5,7,5,unit='pt'))
 built<-ggplot_build(p)
 lims<-bind_rows(lapply(seq_along(built$layout$panel_params),function(i){a<-built$layout$panel_params[[i]];data.frame(panel=i,xmin=a$x.range[1],xmax=a$x.range[2])}))
 stopifnot(nrow(lims)==15,length(unique(lims$xmin))==1,length(unique(lims$xmax))==1)
 write_tsv(lims,file.path(dirname(src),'cell_axis_limits.tsv'))
 write_tsv(q,file.path(dirname(src),'density_qc.tsv'))
 write_tsv(tick,file.path(dirname(src),'transcription_ticks.tsv'))
 write_tsv(poly,file.path(dirname(src),'density_vertices.tsv'))
 write_tsv(data.frame(min=xr[1],max=xr[2]),file.path(dirname(src),'pearson_limits.tsv'))
 p
}
