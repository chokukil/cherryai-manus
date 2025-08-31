#!/usr/bin/env python3
"""
Test script to verify PythonREPL session independence fixes work properly.
This simulates the kind of analysis that was failing with NameError before.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.tools.python_repl import python_repl_tool

def test_session_independence():
    """Test that each code block is self-contained and doesn't rely on previous sessions."""
    
    print("🧪 Testing PythonREPL Session Independence")
    print("=" * 60)
    
    # Test 1: First code block with imports and data loading
    print("\n📝 Test 1: Data loading with imports")
    code1 = '''
# ✅ Session-independent code block 1
import os
import pandas as pd
import numpy as np
from datetime import datetime

# Define paths
PROJECT_ROOT = os.getcwd()
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
ARTIFACTS_DIR = os.path.join(PROJECT_ROOT, 'artifacts')
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Load sample data
data_file = os.path.join(DATA_DIR, 'ion_implant_3lot_dataset.csv')
if os.path.exists(data_file):
    df = pd.read_csv(data_file)
    print(f"✅ Data loaded: {df.shape}")
    print(f"Columns: {list(df.columns)}")
else:
    print(f"❌ Data file not found: {data_file}")
'''
    
    result1 = python_repl_tool(code1)
    print("Result 1:", result1)
    
    # Test 2: Second code block that would previously fail due to missing imports/variables
    print("\n📝 Test 2: Analysis without assuming previous variables exist")
    code2 = '''
# ✅ Session-independent code block 2
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# Re-define paths (session independence)
PROJECT_ROOT = os.getcwd()
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
ARTIFACTS_DIR = os.path.join(PROJECT_ROOT, 'artifacts')
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Re-load data (cannot assume df exists)
data_file = os.path.join(DATA_DIR, 'ion_implant_3lot_dataset.csv')
if os.path.exists(data_file):
    df = pd.read_csv(data_file)
    
    # Basic analysis
    print(f"Data shape: {df.shape}")
    print(f"Data types: {df.dtypes.to_dict()}")
    
    # Statistical summary
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    if len(numeric_columns) > 0:
        print(f"Numeric columns: {list(numeric_columns)}")
        print(f"Summary statistics saved to artifacts")
    else:
        print("No numeric columns found")
else:
    print(f"❌ Data file not found: {data_file}")
'''
    
    result2 = python_repl_tool(code2)
    print("Result 2:", result2)
    
    # Test 3: Visualization block (previously failing with missing imports)
    print("\n📝 Test 3: Visualization with complete imports")
    code3 = '''
# ✅ Session-independent code block 3
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Re-define paths again (session independence)
PROJECT_ROOT = os.getcwd()
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
ARTIFACTS_DIR = os.path.join(PROJECT_ROOT, 'artifacts')
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Re-load data again
data_file = os.path.join(DATA_DIR, 'ion_implant_3lot_dataset.csv')
if os.path.exists(data_file):
    df = pd.read_csv(data_file)
    
    # Create a simple visualization
    plt.figure(figsize=(8, 6))
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    
    if len(numeric_columns) > 0:
        # Simple histogram of first numeric column
        first_col = numeric_columns[0]
        plt.hist(df[first_col].dropna(), bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        plt.title(f'Distribution of {first_col}')
        plt.xlabel(first_col)
        plt.ylabel('Frequency')
        plt.grid(True, alpha=0.3)
        
        # Save plot
        plot_file = os.path.join(ARTIFACTS_DIR, 'test_session_plot.png')
        plt.savefig(plot_file, dpi=150, bbox_inches='tight')
        plt.close()  # Close to free memory
        
        print(f"✅ Plot saved to: {plot_file}")
    else:
        print("❌ No numeric columns available for plotting")
else:
    print(f"❌ Data file not found: {data_file}")
'''
    
    result3 = python_repl_tool(code3)
    print("Result 3:", result3)
    
    print("\n" + "=" * 60)
    print("🎯 Session Independence Test Summary:")
    print(f"   Block 1 (Data loading): {'✅ PASSED' if result1 and 'Data loaded' in result1 else '❌ FAILED'}")
    print(f"   Block 2 (Analysis): {'✅ PASSED' if result2 and 'Data shape' in result2 else '❌ FAILED'}")
    print(f"   Block 3 (Visualization): {'✅ PASSED' if result3 and 'Plot saved' in result3 else '❌ FAILED'}")
    
    # Check if errors occurred
    errors = []
    if result1 and 'Failed to execute' in result1: errors.append(f"Block 1: {result1}")
    if result2 and 'Failed to execute' in result2: errors.append(f"Block 2: {result2}")
    if result3 and 'Failed to execute' in result3: errors.append(f"Block 3: {result3}")
    
    if errors:
        print("\n⚠️  Errors detected:")
        for error in errors:
            print(f"   {error}")
    else:
        print("\n🎉 All blocks executed successfully without NameError!")

if __name__ == "__main__":
    test_session_independence()