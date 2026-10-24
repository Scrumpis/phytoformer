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
 polygons<-list();points<-list();medians<-list();qc<-list();k<-0
 for(i in 1:5){
  ix<-b$plant_target_index[b$plant_category==cats[i]];row<-6-i
  vals<-list(z$pearson[z$targ_idx%in%ix],o$pearson[o$targ_idx%in%ix])
  stopifnot(length(ix)==c(56,11,64,41,3)[i])
  for(j in 1:2){
   v<-vals[[j]];stopifnot(length(v)==length(ix)*5313,all(is.finite(v)));k<-k+1
   d<-density(v,bw=.008,n=1024,from=min(v),to=max(v));height<-d$y/max(d$y)*.18
   baseline<-row+c(.52,.25)[j]
   polygons[[k]]<-data.frame(x=c(d$x,rev(d$x)),y=c(baseline+height,rep(baseline,length(height))),group=k,distribution=c('Shuffled','All comparisons')[j])
   qc[[k]]<-data.frame(category=cats[i],distribution=c('Shuffled','All comparisons')[j],n=length(v),peak_height=max(height),baseline=baseline,top=baseline+max(height),min=min(v),max=max(v))
  }
  v<-b$best_pearson[b$plant_category==cats[i]]
  # Deterministic vertical offsets only: correlation x coordinates are unchanged.
  offset<-if(i==5)c(-.025,0,.025) else (((seq_along(v)*.61803398875)%%1)-.5)*.08
  points[[i]]<-data.frame(x=v,y=row+.04+offset,category=cats[i],color=cols[i],plant_target_index=ix)
  medians[[i]]<-data.frame(x=median(v),y=row-.03,yend=row+.11,category=cats[i])
 }
 poly<-bind_rows(polygons);pt<-bind_rows(points);med<-bind_rows(medians)
 xr<-range(poly$x,pt$x)
 p<-ggplot()+geom_polygon(data=poly,aes(x=x,y=y,group=group,fill=distribution),color=NA,alpha=.8)+
 geom_point(data=pt,aes(x=x,y=y,color=color),size=.85,alpha=.85,stroke=0,show.legend=FALSE)+
 geom_segment(data=med,aes(x=x,xend=x,y=y,yend=yend),linewidth=line_pt(.9),color='black')+
 geom_point(data=data.frame(x=NA_real_,y=NA_real_,distribution='Best matches'),aes(x=x,y=y,fill=distribution),shape=21,na.rm=TRUE)+
 scale_fill_manual(values=c('Shuffled'='#C9C9C9','All comparisons'='#3B6C8E','Best matches'='#555555'),breaks=c('Shuffled','All comparisons','Best matches'),name=NULL)+
 scale_color_identity()+guides(fill=guide_legend(nrow=1,override.aes=list(shape=c(22,22,21),color=NA,alpha=1)))+
 scale_x_continuous(limits=xr,breaks=seq(-.2,.4,.1),expand=expansion(mult=.05))+
 scale_y_continuous(breaks=(5:1)+.34,labels=labels,limits=c(.85,5.82),expand=c(0,0))+
 labs(x=expression(Pearson*'’s '*italic(r)),y=NULL)+theme_fig1()+
 theme(panel.grid=element_blank(),axis.line.y=element_blank(),axis.ticks.y=element_blank(),axis.text.y=element_text(size=5),legend.position='top',legend.text=element_text(size=5),legend.key.width=unit(6,'pt'),legend.key.height=unit(5,'pt'),legend.spacing.x=unit(1,'pt'),legend.margin=margin(0,0,3,0),plot.margin=margin(4,5,7,5,unit='pt'))
 write_tsv(bind_rows(qc),file.path(dirname(src),'density_qc.tsv'))
 write_tsv(pt,file.path(dirname(src),'plotted_best_points.tsv'))
 write_tsv(med,file.path(dirname(src),'plotted_best_medians.tsv'))
 write_tsv(data.frame(min=xr[1],max=xr[2]),file.path(dirname(src),'pearson_limits.tsv'))
 p
}
