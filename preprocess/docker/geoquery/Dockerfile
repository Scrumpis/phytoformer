# syntax=docker/dockerfile:1.7
# Pinned existing acquisition environment; distinct from the figure-rendering R runtime.
ARG GEOQUERY_RUNTIME_IMAGE
FROM ${GEOQUERY_RUNTIME_IMAGE}
COPY LICENSE NOTICE /usr/share/licenses/phytoformer/
RUN Rscript -e 'stopifnot(all(vapply(c("GEOquery", "optparse", "readr", "dplyr", "stringr"), requireNamespace, logical(1), quietly=TRUE))); sessionInfo()'
CMD ["R"]
