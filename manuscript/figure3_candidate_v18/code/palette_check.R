# Qualitative color-vision-deficiency preview using the existing colorspace library.
.libPaths(c('/tmp/phytoformer-final-20261024/plot-libraries/usr/local/lib/R/site-library', .libPaths()))
library(colorspace)
root <- 'manuscript/figure3_candidate_v18'
out <- file.path(root, 'qc')
dir.create(out, showWarnings=FALSE)
negative <- c(217,140,134); neutral <- c(247,247,244); positive <- c(114,183,173)
q <- seq(-1,1,length.out=9)
base <- vapply(q, function(v) {
  endpoint <- if (v < 0) negative else positive
  x <- round(neutral + abs(v)*(endpoint-neutral))
  rgb(x[1],x[2],x[3],maxColorValue=255)
}, character(1))
palettes <- list(Original=base, Protanopia=protan(base, severity=1, linear=TRUE),
                 Deuteranopia=deutan(base, severity=1, linear=TRUE))
table <- data.frame(relative_r=q, Original=base, Protanopia=palettes$Protanopia,
                    Deuteranopia=palettes$Deuteranopia)
write.table(table,file.path(out,'palette_simulations.tsv'),sep='\t',row.names=FALSE,quote=FALSE)
svg <- c('<svg xmlns="http://www.w3.org/2000/svg" width="510pt" height="165pt" viewBox="0 0 510 165">',
         '<rect width="510" height="165" fill="white"/>')
for (i in seq_along(palettes)) {
  y <- 15+(i-1)*48
  svg <- c(svg, sprintf('<text x="8" y="%s" font-family="Arial" font-size="10">%s</text>', y+16,names(palettes)[i]))
  for (j in seq_along(q)) svg <- c(svg, sprintf('<rect x="%s" y="%s" width="39" height="24" fill="%s"/>',135+(j-1)*40,y,palettes[[i]][j]))
}
svg <- c(svg,'<text x="135" y="157" font-family="Arial" font-size="9">negative</text>',
         '<text x="315" y="157" text-anchor="middle" font-family="Arial" font-size="9">zero</text>',
         '<text x="495" y="157" text-anchor="end" font-family="Arial" font-size="9">positive</text>','</svg>')
writeLines(svg,file.path(out,'palette_simulations.svg'))
cat('colorspace',as.character(packageVersion('colorspace')),': protan/deutan severity1, linear RGB; qualitative swatch preview only\n')
print(table)
