#!/bin/bash

echo "==============================================="
echo "CherryAI Streamlit UI Test"
echo "==============================================="

# Activate virtual environment
source .venv/bin/activate

# Export environment variable for Streamlit
export LLM_MODULE='src.agents.llm_st'

echo ""
echo "Starting Streamlit app..."
echo "Access the UI at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run Streamlit
cd app/
streamlit run app.py --server.port 8501 --server.address localhost