#!/bin/bash --login

########## SBATCH Lines for Resource Request ##########
 
#SBATCH --time=72:00:00             # limit of wall clock time - how long the job will run (same as -t)
#SBATCH --nodes=1                 # number of different nodes - could be an exact number or a range of nodes (same as -N)
#SBATCH --ntasks=1                 # number of tasks - how many tasks (nodes) that you require (same as -n)
#SBATCH --cpus-per-task=10           # number of CPUs (or cores) per task (same as -c)
#SBATCH --gpus=a100:1
#SBATCH --mem=128G           # memory required per node. can also make mem per cpu with different --mem-per-cpu=2G
#SBATCH --job-name enformer    # you can give your job a name for easier identification (same as -J)
#SBATCH -o "stdout.%x.%j.%N"
#SBATCH -e "stderr.%x.%j.%N" 

########## Command Lines to Run ##########

#Modules
module purge
module load Conda/3

# Activate enformer conda env
conda activate enformer

#Set Group Permissions for All Outputs
umask 007

date

# Run enformer_
python run_enformer_base_v2.py

date
