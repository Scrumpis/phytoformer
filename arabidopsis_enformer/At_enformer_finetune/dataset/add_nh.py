#!/usr/bin/env python3
# add_nh.py: Add NH:i:<n> tags to BAM
import sys
from collections import defaultdict

aln_dict = defaultdict(list)

for line in sys.stdin:
    if line.startswith('@'):
        sys.stdout.write(line)
    else:
        fields = line.strip().split('\t')
        aln_dict[fields[0]].append(fields)

for qname, records in aln_dict.items():
    nh = len(records)
    for rec in records:
        rec.append(f'NH:i:{nh}')
        sys.stdout.write('\t'.join(rec) + '\n')
