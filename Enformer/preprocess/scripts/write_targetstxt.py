# How it is currently imagined, this will be automatically generated via columns in the sra_geo_metadata.csv but would be dependent on the column numbers to remain the same
# Would there ever be an instance where columns may be missing or appended differently with a new dataset? If so, should we have optional inputs for the columns of each (-description 48colnumer) so it doesn't break?
# Might have to think about a way to make this more robust but extract the same info
# Should also have optional flag to input genome number, if that matters
# Probably can leave simple matching of integer with string for scale and sum_stat. Users could replace any values they wish with an awk one liner.
# I definitely want this all automated for TAIR10

lines = [['index','genome','identifier','file','clip','scale','sum_stat','description']]
lines.append(['0', '2', 'SRR32962270', 'SRR32962270_TAIR10.nh.sorted.bw', '64', '1', 'sum', '12DAG'])

samples_out = open('tair10_atac_targets.txt', 'w')
for line in lines:
    print('\t'.join(line), file=samples_out)
samples_out.close()
