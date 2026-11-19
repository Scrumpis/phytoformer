# syntax=docker/dockerfile:1.7
# Reuse the existing runtime; do not silently reinstall scientific dependencies.
ARG PREPROCESS_RUNTIME_IMAGE
FROM ${PREPROCESS_RUNTIME_IMAGE}
ENV PYTHONDONTWRITEBYTECODE=1
COPY preprocess/docker/basenji_minimal/ /opt/basenji_minimal/
# The maintained float32 percentile/clipping patch matches the executed manuscript SIF.
COPY preprocess/scripts/basenji_data_read.py /opt/basenji_minimal/basenji_data_read.py
COPY LICENSE NOTICE /usr/share/licenses/phytoformer/
ENV PATH="/opt/basenji_minimal:${PATH}"
ENV PYTHONPATH="/opt/basenji_minimal:${PYTHONPATH}"
RUN chmod a+rx /opt/basenji_minimal/*.py && \
    echo '13a5cb28a3a301bcaf15fd6578734ad34832d8991ee08550e925bacbfbd10982  /opt/basenji_minimal/basenji_data_read.py' | sha256sum -c - && \
    echo 'd6c6ec3583526d1df7e1078ecd5ba68fc77ecc7501655a9cf8652292efec60bc  /opt/basenji_minimal/basenji_data_write.py' | sha256sum -c -
RUN python3 - <<'CHECK'
import importlib.metadata as m
import subprocess
expected = {'numpy': '2.1.3', 'pandas': '2.3.0', 'h5py': '3.14.0',
            'tensorflow': '2.19.0', 'pyBigWig': '0.3.24', 'pysam': '0.23.3',
            'pybedtools': '0.12.0'}
for name, version in expected.items():
    assert m.version(name) == version, (name, m.version(name), version)
assert subprocess.check_output(['bwa-mem2', 'version'], stderr=subprocess.DEVNULL, text=True).strip() == '2.2.1'
import tensorflow, pyBigWig, pysam, h5py
print('PASS: executed preprocessing versions, bwa-mem2 and maintained local patches')
CHECK
ENTRYPOINT ["/bin/bash"]
