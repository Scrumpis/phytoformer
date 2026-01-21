# DL_CRE
Deep learning annotation of cis-regulatory elements in plants

## Repo Structure
Needs updating. Will likely change repo structure to only contain the enformer stuff since it's extensive and we want it packaged as a tool and the repo to not be cluttered with things users won't use. If we include any of the DeepCRE or Evo2 stuff in the paper we can have a separate repo for that. I may rename this repo as well.
```
├── annotation/
    ├── README.md
    ├── scripts/
        ├── annotate.sh
├── docker/
   ├── README.md
   ├── enformer/
      ├── Dockerfile
   ├── preprocess/
      ├── Dockerfile
   |── annotation/
       ├── Dockerfile
├── evaluation/ - this dir only contains evaluation of training size on in-domain prediction accuracy
   ├── README.md
   ├── scripts/
       ├── subset.sh
├── finetune/
    ├── README.md
    ├── scripts/
        ├── eval_enformer.py
        ├── finetune_enformer.py
├── preprocess/
    ├── README.md
    ├── scripts/
        ├── align_dedup.sh
├── README.md
├── zeroshot/
    ├── README.md
    ├── scripts/
        ├── eval_zeroshot.py
        ├── run_zeroshot.py

```

## Install scripts
Clone repo
```
git clone https://github.com/Scrumpis/DL_CRE
```
Update scripts to current repo version (if needed). From within DL_CRE directory...
```
git pull
```
