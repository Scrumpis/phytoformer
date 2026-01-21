import pyBigWig
import numpy as np

bw = pyBigWig.open("combined_Col0_CAGE.bw")

# Get full Chr4 signal
chr4_length = bw.chroms()["Chr4"]
cage_chr4 = bw.values("Chr4", 0, chr4_length, numpy=True)
bw.close()
