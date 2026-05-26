FROM bioconductor/bioconductor_docker:RELEASE_3_19

RUN R -e "BiocManager::install('GEOquery', ask=FALSE, update=FALSE)" && \
    R -e "install.packages(c('optparse','dplyr','readr','stringr'), repos='https://cloud.r-project.org')"
