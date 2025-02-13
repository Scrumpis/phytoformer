#!/bin/bash --login


########## SBATCH Lines for Resource Request ##########
 
#SBATCH --time=48:00:00             # limit of wall clock time - how long the job will run (same as -t)
#SBATCH --nodes=1                 # number of different nodes - could be an exact number or a range of nodes (same as -N)
#SBATCH --ntasks=1                 # number of tasks - how many tasks (nodes) that you require (same as -n)
#SBATCH --cpus-per-task=10           # number of CPUs (or cores) per task (same as -c)
#SBATCH --gpus=k80:1
#SBATCH --mem=64G           # memory required per node. can also make mem per cpu with different --mem-per-cpu=2G
#SBATCH --job-name train_deepCRE     # you can give your job a name for easier identification (same as -J)
 

########## Command Lines to Run ##########

#Modules
module purge
module load Conda/3

#Conda Env
cd $HOME    #cd into dir with /anaconda in it
conda activate deep_cre

#Working Directory
cd /mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/DeepCRE/model/  #Where outputs will be created

#Set Group Permissions for All Outputs
umask 007

#Train
python /mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/DeepCRE/model/train_ssr_ssc_models_leaf.py
