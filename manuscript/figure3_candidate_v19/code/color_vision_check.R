# Visual preview of the existing and requested tissue palettes under two CVD simulations.
.libPaths(c('/tmp/phytoformer-final-20261024/plot-libraries/usr/local/lib/R/site-library', .libPaths()))
library(colorspace)
root <- 'manuscript/figure3_candidate_v19'
prov <- jsonlite::fromJSON(file.path(root,'provenance.json'))
old <- unlist(prov$original_tissue_colors)
new <- unlist(prov$final_tissue_colors)
old <- old[names(prov$original_tissue_colors)]
new <- new[names(prov$final_tissue_colors)]
simulate <- function(x,mode) {
  y <- switch(mode, Normal=x, Protanopia=protan(x,severity=1,linear=TRUE), Deuteranopia=deutan(x,severity=1,linear=TRUE))
  names(y)<-names(x);y
}
scenarios <- c('Normal','Protanopia','Deuteranopia')
out <- file.path(root,'qc')
dir.create(out,showWarnings=FALSE)
rows <- list();distance_rows <- list();svg <- c('<svg xmlns="http://www.w3.org/2000/svg" width="650pt" height="210pt" viewBox="0 0 650 210">','<rect width="650" height="210" fill="white"/>')
for(i in seq_along(scenarios)) {
  mode<-scenarios[i]; y<-5+(i-1)*66
  simulated_old<-simulate(old,mode); simulated_new<-simulate(new,mode)
  lab_old<-coords(as(hex2RGB(simulated_old),'LAB'));lab_new<-coords(as(hex2RGB(simulated_new),'LAB'))
  for(t in c('leaf','root','seed','pollen','guard cell')) {
    do<-sqrt(rowSums((lab_old-matrix(lab_old[t,],nrow(lab_old),ncol(lab_old),byrow=TRUE))^2));dn<-sqrt(rowSums((lab_new-matrix(lab_new[t,],nrow(lab_new),ncol(lab_new),byrow=TRUE))^2));do[t]<-Inf;dn[t]<-Inf
    distance_rows[[length(distance_rows)+1]]<-data.frame(vision=mode,tissue=t,before_nearest=names(which.min(do)),before_deltaE76=min(do),after_nearest=names(which.min(dn)),after_deltaE76=min(dn))
  }
  for (j in seq_along(list(old,new))) {
    pal<-if(j==1)simulated_old else simulated_new; yy<-y+(j-1)*24
    svg<-c(svg,sprintf('<text x="5" y="%s" font-family="Arial" font-size="8">%s %s</text>',yy+15,mode,if(j==1)'before' else 'after'))
    for(k in seq_along(pal)) {
      xx<-145+(k-1)*45
      svg<-c(svg,sprintf('<rect x="%s" y="%s" width="41" height="19" fill="%s"/>',xx,yy,pal[k]))
      if(j==2 && i==1)svg<-c(svg,sprintf('<text x="%s" y="%s" text-anchor="middle" font-family="Arial" font-size="5">%s</text>',xx+20.5,y+45,names(pal)[k]))
      rows[[length(rows)+1]]<-data.frame(vision=mode,palette=if(j==1)'before' else 'after',tissue=names(pal)[k],color=unname(pal[k]))
    }
  }
}
svg<-c(svg,'</svg>')
writeLines(svg,file.path(out,'tissue_palette_vision_preview.svg'))
write.table(do.call(rbind,rows),file.path(out,'tissue_palette_vision_preview.tsv'),sep='\t',row.names=FALSE,quote=FALSE)
write.table(do.call(rbind,distance_rows),file.path(out,'changed_tissue_separation.tsv'),sep='\t',row.names=FALSE,quote=FALSE)
cat('colorspace',as.character(packageVersion('colorspace')),'protan/deutan severity1 previews written\n')
