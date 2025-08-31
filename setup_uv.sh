#!/bin/bash

echo "==============================================="
echo "CherryAI UV Environment Setup"
echo "==============================================="

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing UV package manager..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    # Add to PATH
    export PATH="$HOME/.cargo/bin:$PATH"
    echo 'export PATH="$HOME/.cargo/bin:$PATH"' >> ~/.bashrc
    echo "✅ UV installed successfully"
else
    echo "✅ UV is already installed"
fi

# Create virtual environment
echo ""
echo "🔧 Creating UV virtual environment..."
uv venv

# Activate virtual environment
echo ""
echo "🔄 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies from pyproject.toml
echo ""
echo "📚 Installing dependencies..."
uv pip install -e .

# Install additional packages that might not be in pyproject.toml
echo ""
echo "📚 Installing additional packages..."
uv pip install ipykernel jupyter

# Install Playwright browsers
echo ""
echo "🌐 Installing Playwright browsers..."
playwright install chromium

# Create Jupyter kernel
echo ""
echo "📓 Creating Jupyter kernel..."
python -m ipykernel install --user --name=cherryai --display-name "CherryAI"

# Generate test data if not exists
if [ ! -f "data/Amazon_Sale_Report.csv" ]; then
    echo ""
    echo "📊 Generating test data..."
    python scripts/generate_test_data.py
fi

echo ""
echo "==============================================="
echo "✅ Setup Complete!"
echo "==============================================="
echo ""
echo "To activate the environment, run:"
echo "  source .venv/bin/activate"
echo ""
echo "To run the main application:"
echo "  python main.py"
echo ""
echo "To run Streamlit UI:"
echo "  cd app/ && streamlit run app.py"
echo ""
echo "To run tests:"
echo "  python verify_setup.py"
echo "  python test_complex_scenarios.py"
echo ""