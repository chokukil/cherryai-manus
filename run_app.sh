#!/bin/bash

# Activate virtual environment
source .venv/bin/activate

# Move to app directory
cd app

# Run streamlit with python module to ensure correct environment
python -m streamlit run app.py