#!/bin/bash
# Convenience script to run the xiaobot scraper

# Activate conda environment
source ~/miniconda3/etc/profile.d/conda.sh
conda activate python311

# Run the scraper with all arguments passed through
python main.py "$@"
