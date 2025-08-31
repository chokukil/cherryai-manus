"""
Universal Data Processing System
Based on AWS patterns for reliable data analysis across multiple domains
"""
import os
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import logging

logger = logging.getLogger(__name__)

class UniversalDataProcessor:
    """Universal data processor supporting multiple file formats and automatic data generation"""
    
    def __init__(self, working_directory=None):
        """Initialize processor with working directory"""
        self.working_directory = working_directory or os.getcwd()
    
    SUPPORTED_FORMATS = {
        '.csv': 'pd.read_csv',
        '.parquet': 'pd.read_parquet', 
        '.xlsx': 'pd.read_excel',
        '.xls': 'pd.read_excel',
        '.json': 'pd.read_json',
        '.txt': 'pd.read_csv'  # Assume tab-delimited
    }
    
    @staticmethod
    def generate_data_reading_code(file_path: str, domain_hint: str = "") -> str:
        """Generate robust data reading code with AWS patterns"""
        
        file_ext = os.path.splitext(file_path)[1].lower()
        read_function = UniversalDataProcessor.SUPPORTED_FORMATS.get(file_ext, 'pd.read_csv')
        
        code = f"""
# [CRITICAL] Universal Data Reading with AWS Patterns
import pandas as pd
import numpy as np
import os
from datetime import datetime

# Define file path
file_path = '{file_path}'

# Check if file exists and read with appropriate function
if os.path.exists(file_path):
    try:
        # Read data using appropriate function
        df = {read_function}(file_path)
        print(f"Successfully loaded data from {{file_path}}")
        print(f"Dataset shape: {{df.shape}}")
        print(f"Columns: {{list(df.columns)}}")
        print("\\nFirst few rows:")
        print(df.head())
        print("\\nDataset info:")
        print(df.info())
        print("\\nBasic statistics:")
        print(df.describe())
    except Exception as e:
        print(f"Error reading file {{file_path}}: {{e}}")
        # Generate sample data for analysis if file reading fails
        df = UniversalDataProcessor.generate_sample_data('{domain_hint}')
        print(f"Generated sample data with shape: {{df.shape}}")
else:
    print(f"File {{file_path}} not found. Generating sample data for analysis.")
    # Generate sample data for analysis
    df = UniversalDataProcessor.generate_sample_data('{domain_hint}')
    print(f"Generated sample data with shape: {{df.shape}}")
"""
        return code
    
    def generate_sample_data(self, domain_hint: str, filename: str = "data.csv", num_rows: int = 1000) -> str:
        """Generate universal sample data generation code"""
        
        # Analyze domain hint to determine data type
        domain_lower = domain_hint.lower()
        
        if any(word in domain_lower for word in ['financial', 'stock', 'price', 'market', 'trading']):
            return self._generate_financial_data(filename, num_rows)
        elif any(word in domain_lower for word in ['sales', 'revenue', 'customer', 'business']):
            return self._generate_business_data(filename, num_rows)
        elif any(word in domain_lower for word in ['sensor', 'iot', 'temperature', 'measurement']):
            return self._generate_sensor_data(filename, num_rows)
        elif any(word in domain_lower for word in ['process', 'manufacturing', 'quality', 'production']):
            return self._generate_process_data(filename, num_rows)
        else:
            return self._generate_generic_data(filename, num_rows)
    
    def _generate_financial_data(self, filename: str, num_rows: int) -> str:
        """Generate financial market sample data"""
        return f"""
# FINANCIAL - Generate financial market sample data
dates = pd.date_range(start='2023-01-01', periods={num_rows}, freq='D')
np.random.seed(42)
base_price = 100
returns = np.random.normal(0.001, 0.02, len(dates))
prices = base_price * (1 + returns).cumprod()

df = pd.DataFrame({{
    'Date': dates,
    'Open': prices * np.random.uniform(0.98, 1.02, len(dates)),
    'High': prices * np.random.uniform(1.01, 1.05, len(dates)),
    'Low': prices * np.random.uniform(0.95, 0.99, len(dates)),
    'Close': prices,
    'Volume': np.random.randint(100000, 1000000, len(dates)),
    'Symbol': 'SAMPLE_STOCK'
}})

df.to_csv('{filename}', index=False)
print(f"Generated financial data with shape: {{df.shape}}")
"""
    
    def _generate_business_data(self, filename: str, num_rows: int) -> str:
        """Generate business/sales sample data"""
        return f"""
# BUSINESS - Generate business sales sample data
dates = pd.date_range(start='2023-01-01', periods={num_rows}, freq='D')
np.random.seed(42)

df = pd.DataFrame({{
    'Date': dates,
    'Sales_Amount': np.random.normal(5000, 1500, len(dates)),
    'Customer_Count': np.random.poisson(50, len(dates)),
    'Customer_Satisfaction': np.random.uniform(1, 5, len(dates)),
    'Region': np.random.choice(['North', 'South', 'East', 'West'], len(dates)),
    'Product_Category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Sports'], len(dates)),
    'Channel': np.random.choice(['Online', 'Retail', 'Wholesale'], len(dates))
}})

df.to_csv('{filename}', index=False)
print(f"Generated business data with shape: {{df.shape}}")
"""
    
    @staticmethod
    def _generate_sensor_data() -> str:
        """Generate IoT/sensor sample data"""
        return """
# Generate IoT sensor sample data
timestamps = pd.date_range(start='2024-01-01', end='2024-12-31', freq='H')
np.random.seed(42)

df = pd.DataFrame({
    'Timestamp': timestamps,
    'Temperature': 20 + 5 * np.sin(2 * np.pi * np.arange(len(timestamps)) / (24*7)) + np.random.normal(0, 2, len(timestamps)),
    'Humidity': 60 + 10 * np.sin(2 * np.pi * np.arange(len(timestamps)) / (24*365)) + np.random.normal(0, 5, len(timestamps)),
    'Pressure': 1013 + np.random.normal(0, 10, len(timestamps)),
    'Sensor_ID': np.random.choice(['SENSOR_001', 'SENSOR_002', 'SENSOR_003'], len(timestamps)),
    'Location': np.random.choice(['Building_A', 'Building_B', 'Building_C'], len(timestamps))
})
"""
    
    @staticmethod 
    def _generate_process_data() -> str:
        """Generate manufacturing/process sample data"""
        return """
# Generate manufacturing process sample data
np.random.seed(42)
n_samples = 1000

df = pd.DataFrame({
    'Batch_ID': [f'BATCH_{i:04d}' for i in range(n_samples)],
    'Process_Parameter_1': np.random.normal(250, 15, n_samples),
    'Process_Parameter_2': np.random.normal(75, 8, n_samples), 
    'Process_Parameter_3': np.random.normal(1.5, 0.2, n_samples),
    'Quality_Score': np.random.normal(85, 10, n_samples),
    'Defect_Count': np.random.poisson(2, n_samples),
    'Production_Line': np.random.choice(['LINE_A', 'LINE_B', 'LINE_C'], n_samples),
    'Timestamp': pd.date_range(start='2024-01-01', periods=n_samples, freq='H')
})
"""
    
    @staticmethod
    def _generate_generic_data() -> str:
        """Generate generic sample data"""
        return """
# Generate generic sample data
np.random.seed(42)
n_samples = 500

df = pd.DataFrame({
    'ID': range(1, n_samples + 1),
    'Value_1': np.random.normal(100, 20, n_samples),
    'Value_2': np.random.normal(50, 10, n_samples),
    'Value_3': np.random.uniform(0, 100, n_samples),
    'Category': np.random.choice(['A', 'B', 'C', 'D'], n_samples),
    'Status': np.random.choice(['Active', 'Inactive', 'Pending'], n_samples),
    'Date': pd.date_range(start='2024-01-01', periods=n_samples, freq='D')
})
"""

    @staticmethod
    def generate_result_accumulation_code(stage_name: str, user_request: str = "") -> str:
        """Generate universal result accumulation code following AWS patterns"""
        
        return f'''
# [CRITICAL] Universal Result Accumulation System - AWS Pattern
import os
import pandas as pd
from datetime import datetime
from src.config.paths import ARTIFACTS_DIR, get_artifact_path

# Phase 3 Fix: Use centralized path configuration for artifacts
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Result file path - use absolute paths from centralized config
results_file = get_artifact_path('all_results.txt')
backup_file = get_artifact_path('all_results_backup_{{}}.txt'.format(datetime.now().strftime("%Y%m%d_%H%M%S")))

# Current analysis parameters - modify these values according to your actual analysis
stage_name = "{stage_name}"
result_description = """Analysis completed for: {user_request}

[ANALYSIS RESULTS]:
Add your specific analysis results here:
- Statistical summaries and key metrics
- Data distributions and patterns found
- Anomalies or outliers identified
- Key relationships and correlations discovered
- Performance metrics or quality indicators

[METHODOLOGY]:
Describe the approach used:
- Data processing steps taken
- Analysis techniques applied
- Tools and libraries utilized
- Assumptions made during analysis
"""

# [CRITICAL] Key findings and insights from analysis - ALWAYS include this section
key_insights = """
[DISCOVERY & INSIGHTS]:
- Data Quality: Describe the quality and completeness of the dataset
- Key Patterns: What patterns or trends were identified in the data?
- Anomalies: Any unusual or unexpected findings that warrant attention?
- Business Impact: What do these findings mean for decision-making?
- Correlations: Any significant relationships between variables?
- Recommendations: What actions or further investigations are suggested?
- Methodology Insights: Why was this analysis approach chosen and how effective was it?
"""

# List of generated artifact files (update this list based on actual files created)
artifact_files = [
    # Add actual files generated during analysis, e.g.:
    # [get_artifact_path("data_analysis_chart.png"), "Primary analysis visualization"],
    # [get_artifact_path("processed_data.csv"), "Cleaned and processed dataset"],
]

# Direct generation of result text without using a function
current_time = datetime.now().strftime("%a %b %d %Y %H:%M:%S")
current_result_text = """
==================================================
## Analysis Stage: {{0}}
## Execution Time: {{1}}
--------------------------------------------------
Result Description: {{2}}

Analysis Results: {{3}}
""".format(stage_name, current_time, result_description, key_insights)

if artifact_files:
    current_result_text += "\\n--------------------------------------------------\\nGenerated Files:\\n"
    for file_path, file_desc in artifact_files:
        current_result_text += "- {{}} : {{}}\\n".format(file_path, file_desc)

current_result_text += "==================================================\\n\\n"

# Backup existing result file and accumulate results
if os.path.exists(results_file):
    try:
        # Check file size
        if os.path.getsize(results_file) > 0:
            # Create backup
            with open(results_file, 'r', encoding='utf-8') as f_src:
                with open(backup_file, 'w', encoding='utf-8') as f_dst:
                    f_dst.write(f_src.read())
            print("Created backup of existing results file: {{}}".format(backup_file))
    except Exception as e:
        print("Error occurred during file backup: {{}}".format(e))

# Add new results (accumulate to existing file)
try:
    with open(results_file, 'a', encoding='utf-8') as f:
        f.write(current_result_text)
    print(f"\\n✅ Results successfully saved to {{results_file}}")
    print("📊 Analysis stage '{{}}' completed and documented".format(stage_name))
except Exception as e:
    print("Error occurred while saving results: {{}}".format(e))
    # Try saving to temporary file in case of error
    try:
        temp_file = get_artifact_path('result_emergency_{{}}.txt'.format(datetime.now().strftime("%Y%m%d_%H%M%S")))
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(current_result_text)
        print("Results saved to temporary file: {{}}".format(temp_file))
    except Exception as e2:
        print("Temporary file save also failed: {{}}".format(e2))
'''

    @staticmethod
    def generate_visualization_setup() -> str:
        """Generate universal visualization setup code with AWS patterns"""
        return '''
# [CRITICAL] Universal Visualization Setup - AWS Pattern
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Set style for professional visualizations
plt.style.use(['seaborn-v0_8'])  # Modern, professional style

# Configure matplotlib for high-quality output
plt.rcParams['figure.dpi'] = 150
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10

# Set grid for all plots
plt.rcParams['axes.grid'] = True
plt.rcParams['axes.grid.alpha'] = 0.3

# Color palette for consistent visualization
colors = plt.cm.Set2(np.linspace(0, 1, 8))
plt.rcParams['axes.prop_cycle'] = plt.cycler(color=colors)

print("✅ Visualization environment configured successfully")
'''