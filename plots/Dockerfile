FROM rocker/tidyverse:4.3.3

LABEL org.opencontainers.image.title="tidyverse 4.3.3 with rtracklayer"
LABEL org.opencontainers.image.description="rocker/tidyverse:4.3.3 plus Bioconductor genomic packages"

ENV DEBIAN_FRONTEND=noninteractive

USER root

# System development libraries needed by Rhtslib, Rsamtools,
# GenomicAlignments, and rtracklayer.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    pkg-config \
    libbz2-dev \
    liblzma-dev \
    zlib1g-dev \
    libcurl4-openssl-dev \
    libssl-dev \
    libxml2-dev \
    fontconfig \
    fonts-liberation2 \
    && rm -rf /var/lib/apt/lists/*

# Open font for new public plots; no local font files are copied into the image.
RUN test "$(fc-match -f '%{family}' 'Liberation Sans')" = 'Liberation Sans'

# R 4.3 uses Bioconductor 3.18.
RUN Rscript -e ' \
    options(repos = c(CRAN = "https://cloud.r-project.org")); \
    if (!requireNamespace("BiocManager", quietly = TRUE)) \
        install.packages("BiocManager"); \
    BiocManager::install( \
        version = "3.18", \
        ask = FALSE, \
        update = FALSE \
    ); \
    BiocManager::install( \
        c( \
            "Rhtslib", \
            "Rsamtools", \
            "GenomicAlignments", \
            "rtracklayer" \
        ), \
        ask = FALSE, \
        update = FALSE, \
        Ncpus = parallel::detectCores() \
    )'

# Confirm the packages can actually load.
RUN Rscript -e ' \
    library(Rhtslib); \
    library(Rsamtools); \
    library(GenomicAlignments); \
    library(rtracklayer); \
    cat("All Bioconductor packages loaded successfully.\n"); \
    cat("rtracklayer version:", \
        as.character(packageVersion("rtracklayer")), "\n")'

CMD ["R"]
