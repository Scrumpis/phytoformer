# Existing published plotting runtime, with the exact manuscript-library additions.
FROM scrumpis/phytoformer-plots@sha256:8431fab75520d48c759da4633afc751daf5d84eacc1f72dd56069bc96853fc60
LABEL org.opencontainers.image.title="Phytoformer manuscript plotting"
ENV R_LIBS=/opt/phytoformer-r-library
COPY requirements.tsv install_library.R /opt/phytoformer-plotting/
RUN Rscript /opt/phytoformer-plotting/install_library.R "$R_LIBS"
CMD ["R"]
