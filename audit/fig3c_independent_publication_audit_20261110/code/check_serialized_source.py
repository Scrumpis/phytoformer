"""Verify retained source TFRecord sequence bytes against source reference contexts.

565 existing records, CPU only; no preprocessing, training or model execution.
"""
from reconstruct import *
import gzip, struct
from tfrecord.example_pb2 import Example

def main():
    fa=AT/'data/GCF_000001735.4_TAIR10.1_genomic_clean.fa';record(fa,'source training reference')
    ref={};c=None
    for l in fa.open():
        if l.startswith('>'):c=l[1:].split()[0];ref[c]=[]
        else:ref[c].append(l.strip().upper())
    lookup=np.full(256,4,np.uint8)
    for i,b in enumerate(b'ACGT'):lookup[b]=i
    ref={c:lookup[np.frombuffer(''.join(v).encode(),np.uint8)] for c,v in ref.items()}
    contexts=collections.defaultdict(dict)
    for l in (TARGET.parent/'sequences.bed').read_text().splitlines():
        c,s,e,part=l.split();s=int(s)-40960;e=int(e)+40960
        sequence=np.concatenate([np.full(max(0,-s),4,np.uint8),ref[c][max(0,s):min(e,len(ref[c]))],np.full(max(0,e-len(ref[c])),4,np.uint8)])
        assert len(sequence)==196608
        seq=sequence.tobytes();contexts[part][hashlib.sha256(seq).hexdigest()]=(c,s,e)
    results=[]
    for part in ['train','valid','test']:
        found=[]
        for p in sorted((TARGET.parent/'tfrecords').glob(part+'-*.tfr')):
            record(p,'serialized source training/validation/test records')
            n=0
            with gzip.open(p,'rb') as f:
                while True:
                    header=f.read(12)
                    if not header:break
                    assert len(header)==12;L=struct.unpack('<Q',header[:8])[0];buf=f.read(L);crc=f.read(4);assert len(buf)==L and len(crc)==4
                    ex=Example();ex.ParseFromString(buf);feat=ex.features.feature
                    seq=feat['sequence'].bytes_list.value[0];target=feat['target'].bytes_list.value[0]
                    assert len(seq)==196608 and len(target)==896*176*2
                    assert np.isfinite(np.frombuffer(target,np.float16)).all()
                    digest=hashlib.sha256(seq).hexdigest();assert digest in contexts[part],(p,n,'source reference mismatch')
                    found.append(digest);n+=1
            results.append(dict(partition=part,path=str(p),records=n,all_source_sequences_match=True,target_shape='896x176 float16',target_values_finite=True))
        assert len(found)==len(contexts[part]) and set(found)==set(contexts[part]) and len(found)==len(set(found))
    # Compare retained bytes with the producing run's recorded training hashes.
    provenance=AT/'finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42.provenance.20260828T082502-0400.txt'
    for l in provenance.read_text().splitlines():
        if '  /' in l:
            digest,path=l.split('  ',1)
            if path in inputs:assert inputs[path]['sha256']==digest,(path,'historical byte mismatch')
    table('verification/SERIALIZED_SOURCE_RECORDS.tsv',results);table('SOURCE_RECORD_HASHES.tsv',inputs.values())
    dump('verification/SERIALIZED_SOURCE_CHECK.json',dict(status='PASS',records=sum(r['records'] for r in results),
        full_context_sequence_bytes_equal_TAIR10=True,all_target_arrays_finite_896_by176_float16=True,
        historical_TFRecord_hashes_match=True,target_signal_values_not_rebuilt_from_donor_reads=True,TFRecord_CRC_not_recomputed=True))
    print('Source serialized record checks PASS',sum(r['records'] for r in results))

if __name__=='__main__':main()
