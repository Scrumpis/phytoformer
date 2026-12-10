#!/usr/bin/env Rscript
# Rebuild only the four exact manuscript plotting additions, leaving base packages unchanged.
args <- commandArgs(trailingOnly=TRUE)
if (length(args) < 1 || length(args) > 2) stop('Usage: Rscript install_library.R NEW_LIBRARY [SOURCE_CACHE]')
script <- sub('^--file=', '', grep('^--file=', commandArgs(FALSE), value=TRUE)[1])
requirements <- read.delim(file.path(dirname(normalizePath(script)), 'requirements.tsv'), stringsAsFactors=FALSE)
lib <- args[1]
if (dir.exists(lib) && length(list.files(lib, all.files=TRUE, no..=TRUE))) stop('Use a new empty library')
dir.create(lib, recursive=TRUE, showWarnings=FALSE)
lib <- normalizePath(lib)
.libPaths(c(lib, .libPaths()))
cache <- if(length(args)==2) normalizePath(args[2], mustWork=TRUE) else tempdir()
for (i in seq_len(nrow(requirements))) {
  row <- requirements[i,]
  source <- file.path(cache, paste0(row$package, '_', row$version, '.tar.gz'))
  if (!file.exists(source)) {
    if(length(args)==2) stop('Missing offline source: ', source)
    download.file(row$url, source, mode='wb', quiet=TRUE)
  }
  actual <- system2('sha256sum', shQuote(source), stdout=TRUE)
  if (!identical(strsplit(actual, ' +')[[1]][1], row$sha256)) stop('Source checksum mismatch: ', row$package)
  install.packages(source, repos=NULL, type='source', lib=lib)
  installed <- unname(read.dcf(file.path(lib, row$package, 'DESCRIPTION'))[1,'Version'])
  if (!identical(installed, row$version)) stop('Installed version mismatch: ', row$package)
}
stopifnot(as.character(packageVersion('ggplot2')) == '3.5.0')
for (p in c(requirements$package, 'ggplot2', 'rtracklayer', 'Rsamtools')) {
  loadNamespace(p)
  cat(p, as.character(packageVersion(p)), '\n')
}
cat('PASS: exact manuscript plotting library rebuilt from verified sources\n')
