lines = [['index','genome','identifier','file','clip','scale','sum_stat','description']]
lines.append(['0', '2', 'SRR32962270', 'SRR32962270_TAIR10.nh.sorted.bw', '64', '1', 'sum', '12DAG'])

samples_out = open('tair10_atac_targets.txt', 'w')
for line in lines:
    print('\t'.join(line), file=samples_out)
samples_out.close()
