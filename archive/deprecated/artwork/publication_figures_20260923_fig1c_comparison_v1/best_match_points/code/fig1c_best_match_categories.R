suppressPackageStartupMessages({library(tidyverse);library(ggplot2)})
script_file_arg<-grep('^--file=',commandArgs(FALSE),value=TRUE)
script_dir<-dirname(normalizePath(sub('^--file=','',script_file_arg[1])))
source(file.path(script_dir,'fig1_theme.R'))
make_fig1c<-function(infile){
 point_design <- grepl('best_match_points',infile,fixed=TRUE)
 b<-read_tsv(infile,show_col_types=FALSE);src<-dirname(infile)
 o<-read_tsv(file.path(src,'fig1_pairwise_metrics.tsv'),show_col_types=FALSE)
 z<-read_tsv(file.path(src,'fig1_shuffled_pairwise_metrics.tsv'),show_col_types=FALSE)
 q<-read_tsv(file.path(src,'fig1_shuffled_best_matches.tsv'),show_col_types=FALSE)
 cats<-c('Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription')
 labels<-c('Active histone\n(n = 56)','H2A.Z\n(n = 11)','Accessibility\n(n = 64)','Repressive histone\n(n = 41)','Transcription\n(n = 3)')
 cols<-c('#2E8B57','#6FA8DC','#C43F45','#7B3294','#D98989')
 bg<-list();central<-list();pts<-list();med<-list();ref<-list();qc<-list();k<-0
 for(i in 1:5){
  ix<-b$plant_target_index[b$plant_category==cats[i]]
  vals<-list(z$pearson[z$targ_idx%in%ix],o$pearson[o$targ_idx%in%ix],b$best_pearson[b$plant_category==cats[i]])
  stopifnot(length(ix)==c(56,11,64,41,3)[i],length(vals[[1]])==length(ix)*5313,length(vals[[2]])==length(ix)*5313)
  for(j in 1:3){
   k<-k+1;v<-vals[[j]]
   qc[[k]]<-data.frame(category=cats[i],distribution=c('Shuffled','All comparisons','Best matches')[j],n=length(v),median=median(v),min=min(v),max=max(v))
   if(j<3||(!point_design&&i<5)){
    d<-density(v,bw=.008,n=1024,from=min(v),to=max(v));w<-d$y/max(d$y)*ifelse(j<3,.34,.135)
    xx<-if(j==1)c(i-w,rep(i,length(w))) else if(j==2)c(rep(i,length(w)),rev(i+w)) else c(i-w,rev(i+w))
    poly<-data.frame(x=xx,y=c(d$x,rev(d$x)),group=k,fill=if(j==1)'#C9C9C9' else if(j==2)'#3B6C8E' else cols[i])
    if(j<3)bg[[k]]<-poly else central[[k]]<-poly
   }
  }
  v<-vals[[3]]
  # Fixed deterministic horizontal offsets; all y values remain exact.
  jitter<-if(i==5)c(-.028,0,.028) else (((seq_along(v)*.61803398875)%%1)-.5)*.18
  if(point_design||i==5)pts[[i]]<-data.frame(x=i+jitter,y=v,fill=cols[i])
  med[[i]]<-data.frame(x=i-.13,xend=i+.13,y=median(v))
  nq<-q$shuffled_best_pearson[q$plant_target_index%in%ix];stopifnot(length(nq)==length(ix))
  ref[[i]]<-data.frame(x=i,y=median(nq))
 }
 # Same data range and default 5% expansion as preceding candidate.
 yr<-range(bind_rows(qc)$min,bind_rows(qc)$max)
 keys<-c('Shuffled','All comparisons','Best matches');if(point_design)keys<-c(keys,'Shuffled-best median')
 keycolors<-setNames(c('#C9C9C9','#3B6C8E','#555555','#AAAAAA')[seq_along(keys)],keys)
 keyshapes<-c(22,22,16,95)[seq_along(keys)]
 p<-ggplot()+geom_hline(yintercept=0,color='grey65',linewidth=line_pt(.25))+
 geom_polygon(data=bind_rows(bg),aes(x=x,y=y,group=group,fill=fill),color='grey45',linewidth=line_pt(.3),alpha=.85,show.legend=FALSE)
 if(length(central))p<-p+geom_polygon(data=bind_rows(central),aes(x=x,y=y,group=group,fill=fill),color='grey30',linewidth=line_pt(.3),alpha=.95,show.legend=FALSE)
 p<-p+geom_point(data=bind_rows(pts),aes(x=x,y=y,fill=fill),shape=21,size=1.1,stroke=.12,color='grey25',alpha=.85,show.legend=FALSE)
 if(point_design)p<-p+geom_point(data=bind_rows(ref),aes(x=x,y=y),shape=95,color='#999999',size=3.1,show.legend=FALSE)
 p<-p+geom_segment(data=bind_rows(med),aes(x=x,xend=xend,y=y,yend=y),linewidth=line_pt(.9),color='black')+
 geom_point(data=data.frame(x=NA_real_,y=NA_real_,key=factor(keys,levels=keys)),aes(x=x,y=y,color=key),na.rm=TRUE)+
 scale_color_manual(values=keycolors,breaks=keys,name=NULL)+
 guides(color=guide_legend(nrow=if(point_design)2 else 1,byrow=TRUE,override.aes=list(shape=keyshapes,fill=unname(keycolors),size=c(1.8,1.8,1.5,3)[seq_along(keys)])))+
 scale_fill_identity()+scale_x_continuous(breaks=1:5,labels=labels,limits=c(.5,5.5),expand=c(0,0))+
 scale_y_continuous(breaks=seq(-.2,.4,.1),limits=yr)+
 labs(x=NULL,y=expression(Pearson*'’s '*italic(r)))+theme_fig1()+
 theme(panel.grid=element_blank(),axis.ticks.x=element_blank(),axis.line.x=element_blank(),axis.text.x=element_text(size=5,lineheight=.9),legend.position='top',legend.text=element_text(size=5),legend.key.width=unit(7,'pt'),legend.key.height=unit(6,'pt'),legend.spacing.x=unit(2,'pt'),legend.margin=margin(0,0,2,0),plot.margin=margin(4,5,7,5,unit='pt'))
 write_tsv(bind_rows(qc),file.path(dirname(src),'panel_c_qc.tsv'))
 write_tsv(bind_rows(ref),file.path(dirname(src),'shuffled_best_median_markers.tsv'))
 write_tsv(data.frame(lower=yr[1],upper=yr[2],expanded_lower=yr[1]-.05*diff(yr),expanded_upper=yr[2]+.05*diff(yr)),file.path(dirname(src),'panel_c_y_limits.tsv'))
 p
}
