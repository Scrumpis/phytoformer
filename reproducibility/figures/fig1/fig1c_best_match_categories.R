suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'../../../plots/fig1_theme.R'))
make_fig1c<-function(infile){
 src<-dirname(infile);root<-dirname(src)
 b<-read_tsv(infile,show_col_types=FALSE)
 z<-read_tsv(file.path(src,'fig1_shuffled_best_matches.tsv'),show_col_types=FALSE)
 stopifnot(nrow(b)==176,nrow(z)==176,!anyDuplicated(b$plant_target_index),!anyDuplicated(z$plant_target_index))
 b<-left_join(b,z,by=c('plant_target_index','plant_identifier'))
 stopifnot(all(is.finite(b$shuffled_best_pearson)))
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone\nn = 56','H2A.Z\nn = 11','Accessibility\nn = 64','Repressive histone\nn = 41','Transcription\nn = 3')
 cols<-c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989')
 polys<-list();summaries<-list();points<-list();k<-0
 for(i in seq_along(cats)){
  q<-b[b$plant_category==cats[i],];stopifnot(nrow(q)==c(56,11,64,41,3)[i])
  for(j in 1:2){
   k<-k+1;v<-if(j==1)q$shuffled_best_pearson else q$best_pearson
   sx<-i+c(-.19,.19)[j];color<-if(j==1)'#BFBFBF' else cols[i]
   if(length(v)>3){
    den<-density(v,bw=.025,n=512,from=min(v),to=max(v));w<-.155*den$y/max(den$y)
    polys[[k]]<-data.frame(x=c(sx-w,rev(sx+w)),y=c(den$x,rev(den$x)),group=k,fill=color)
   }
   # Deterministic horizontal offsets only for visibility; every y is the exact raw r.
   offsets<-if(length(v)==3)c(-.065,0,.065) else seq(-.085,.085,length.out=length(v))[order(order(q$plant_target_index))]
   points[[k]]<-data.frame(category=cats[i],distribution=c('Shuffled best matches','Observed best matches')[j],plant_target_index=q$plant_target_index,plant_identifier=q$plant_identifier,x=sx+offsets,y=v,color=color,alpha=if(j==1).55 else .9)
   summaries[[k]]<-data.frame(category=cats[i],distribution=c('Shuffled best matches','Observed best matches')[j],n=length(v),median=median(v),mean=mean(v),q25=quantile(v,.25),q75=quantile(v,.75),summary_x=sx,kde=length(v)>3,bandwidth=if(length(v)>3).025 else NA_real_)
  }
 }
 s<-bind_rows(summaries);d<-bind_rows(points)
 write_tsv(s,file.path(root,'density_qc.tsv'));write_tsv(s,file.path(root,'best_match_summary.tsv'))
 write_tsv(d,file.path(root,'plotted_best_match_values.tsv'))
 p<-ggplot()+geom_hline(yintercept=0,color='black',linetype='dotted',linewidth=line_pt(.4))+
  geom_polygon(data=bind_rows(polys),aes(x=x,y=y,group=group,fill=fill),alpha=.42,color='grey55',linewidth=line_pt(.25))+
  geom_point(data=d,aes(x=x,y=y,color=color,alpha=alpha),size=.65,shape=16,stroke=0)+
  geom_segment(data=s,aes(x=summary_x-.09,xend=summary_x+.09,y=median,yend=median),linewidth=line_pt(.85),color='black')+
  scale_fill_identity()+scale_color_identity()+scale_alpha_identity()+
  scale_x_continuous(breaks=1:5,labels=labels,limits=c(.5,5.5),expand=c(0,0))+
  scale_y_continuous(limits=c(-.02,.45),breaks=seq(0,.4,.1),expand=c(0,0))+
  labs(x=NULL,y=expression(Pearson*'’s '*italic(r)),subtitle=' ')+
  theme_fig1()+theme(panel.grid=element_blank(),axis.ticks.x=element_blank(),axis.line.x=element_blank(),axis.title.y=element_text(size=AXIS_TITLE_SIZE,family=FONT_FAMILY),axis.text.x=element_text(size=AXIS_TEXT_SIZE,family=FONT_FAMILY,lineheight=.95),plot.subtitle=element_text(size=5,hjust=.5),plot.margin=margin(4,5,7,5,unit='pt'))
 # Schematic legend glyphs, not additional data distributions. Blank subtitle
 # preserves the exact parent panel geometry while the key moves inside the axes.
 u<-seq(-1,1,length.out=81);w<-(1-u^2)*(exp(-((u+.25)/.38)^2)+.65*exp(-((u-.38)/.25)^2));w<-.06*w/max(w)
 key<-bind_rows(lapply(1:2,function(j){cx<-c(4.36,4.58)[j];data.frame(x=c(cx-w,rev(cx+w)),y=c(.375+.015*u,rev(.375+.015*u)),group=j,fill=c('#BFBFBF','#2E8B57')[j])}))
 p<-p+geom_polygon(data=key,aes(x=x,y=y,group=group,fill=fill),color='grey55',linewidth=line_pt(.25),alpha=.65)+
 annotate('segment',x=c(4.36,4.58)-.034,xend=c(4.36,4.58)+.034,y=.375,yend=.375,color='black',linewidth=line_pt(.7))+
 annotate('text',x=c(4.432,4.508),hjust=c(1,0),y=.402,label=c('Shuffled','Observed'),family=FONT_FAMILY,size=text_pt(5))
 stopifnot(nrow(d)==350,all(d$y>=-.02),all(d$y<=.45),sum(s$kde)==8)
 p
}
