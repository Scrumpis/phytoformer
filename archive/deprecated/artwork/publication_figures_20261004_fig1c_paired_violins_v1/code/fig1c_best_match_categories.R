suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'fig1_theme.R'))
make_fig1c<-function(infile,style='split'){
 stopifnot(style%in%c('split','grouped'))
 b<-read_tsv(infile,show_col_types=FALSE);src<-dirname(infile);root<-dirname(src)
 o<-read_tsv(file.path(src,'fig1_pairwise_metrics.tsv'),show_col_types=FALSE)
 z<-read_tsv(file.path(src,'fig1_shuffled_pairwise_metrics.tsv'),show_col_types=FALSE)
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone\nn = 56','H2A.Z\nn = 11','Accessibility\nn = 64','Repressive histone\nn = 41','Transcription\nn = 3')
 cols<-c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989')
 polys<-list();summaries<-list();members<-list();k<-0
 for(i in seq_along(cats)){
  ix<-b$plant_target_index[b$plant_category==cats[i]]
  stopifnot(length(ix)==c(56,11,64,41,3)[i],!anyDuplicated(ix))
  members[[i]]<-data.frame(category=cats[i],plant_target_index=ix)
  vals<-list(z$pearson[z$targ_idx%in%ix],o$pearson[o$targ_idx%in%ix])
  for(j in 1:2){
   k<-k+1;v<-vals[[j]];stopifnot(length(v)==length(ix)*5313,all(is.finite(v)))
   # Full category-specific arrays; common absolute bandwidth; no downsampling.
   # Trim smoothing support to actual extrema; normalize each peak equally.
   den<-density(v,bw=.008,n=1024,from=min(v),to=max(v));w<-den$y/max(den$y)
   color<-if(j==1)'#BFBFBF' else cols[i]
   if(style=='split'){
    side<-if(j==1)-1 else 1
    px<-c(i,i+side*.34*w,i);py<-c(min(v),den$x,max(v));sx<-i+side*.105
   }else{
    sx<-i+c(-.19,.19)[j];px<-c(sx-.155*w,rev(sx+.155*w));py<-c(den$x,rev(den$x))
   }
   polys[[k]]<-data.frame(x=px,y=py,group=k,fill=color)
   q<-quantile(v,c(.25,.5,.75),type=7,names=FALSE)
   summaries[[k]]<-data.frame(category=cats[i],distribution=c('Shuffled','Observed')[j],n=length(v),n_tracks=length(ix),mean=mean(v),median=q[2],q25=q[1],q75=q[3],variance=mean((v-mean(v))^2),min=min(v),max=max(v),bandwidth=.008,summary_x=sx,color=color)
  }
 }
 s<-bind_rows(summaries);pdat<-bind_rows(polys)
 write_tsv(s,file.path(root,paste0(style,'_summary_qc.tsv')))
 write_tsv(pdat,file.path(root,paste0(style,'_violin_coordinates.tsv')))
 if(style=='split'){
  write_tsv(s,file.path(root,'density_qc.tsv'))
  write_tsv(bind_rows(members),file.path(root,'category_membership.tsv'))
 }
 p<-ggplot()+geom_hline(yintercept=0,color='grey85',linewidth=line_pt(.25))+
  geom_polygon(data=pdat,aes(x=x,y=y,group=group,fill=fill),color='grey45',linewidth=line_pt(.25),alpha=.85)+
  geom_segment(data=s,aes(x=summary_x,xend=summary_x,y=q25,yend=q75),linewidth=line_pt(.65),color='grey20')+
  geom_segment(data=s,aes(x=summary_x-.05,xend=summary_x+.05,y=median,yend=median),linewidth=line_pt(.8),color='black')+
  scale_fill_identity()+scale_x_continuous(breaks=1:5,labels=labels,limits=c(.5,5.5),expand=c(0,0))+
  scale_y_continuous(limits=c(-.32,.45),breaks=seq(-.3,.4,.1),expand=c(0,0))+
  labs(x=NULL,y=expression(Pearson*'’s '*italic(r)),subtitle='Shuffled (left)   Observed (right)')+
  theme_fig1()+theme(panel.grid=element_blank(),axis.ticks.x=element_blank(),axis.line.x=element_blank(),axis.text.x=element_text(size=5,lineheight=.95),plot.subtitle=element_text(size=5,hjust=.5),plot.margin=margin(4,5,7,5,unit='pt'))
 built<-ggplot_build(p)
 stopifnot(nrow(s)==10,all(s$min>=-.32),all(s$max<=.45),length(unique(built$data[[2]]$group))==10)
 p
}
