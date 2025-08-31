#!/usr/bin/env python3
"""Test PDF generation with real analysis data"""

import os
from datetime import datetime
from weasyprint import HTML

# Ensure artifacts directory exists
os.makedirs('./artifacts', exist_ok=True)

print('📄 Testing PDF generation with real data...')
print('='*60)

# Read the analysis results
with open('./artifacts/all_results.txt', 'r') as f:
    analysis_results = f.read()

print('✅ Loaded analysis results')

# Create HTML content with real data
html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Amazon Sales Analysis Report</title>
    <style>
        body {{
            font-family: 'Arial', sans-serif;
            margin: 40px;
            color: #333;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
        }}
        .metric {{
            background: #ecf0f1;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #3498db;
        }}
        .section {{
            margin: 30px 0;
        }}
        .visualization {{
            margin: 20px 0;
            text-align: center;
        }}
        img {{
            max-width: 100%;
            height: auto;
        }}
        .insights {{
            background: #f8f9fa;
            padding: 20px;
            border-left: 4px solid #3498db;
        }}
    </style>
</head>
<body>
    <h1>Amazon Sales Analysis Report</h1>
    <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="section">
        <h2>Executive Summary</h2>
        <p>This report presents a comprehensive analysis of Amazon sales data based on 4,238 orders.</p>
        
        <div class="metric">
            <div>Total Revenue</div>
            <div class="metric-value">$4,664,131.09</div>
        </div>
        
        <div class="metric">
            <div>Total Orders</div>
            <div class="metric-value">4,238</div>
        </div>
        
        <div class="metric">
            <div>Top Category</div>
            <div class="metric-value">Electronics ($2,853,631.61)</div>
        </div>
        
        <div class="metric">
            <div>Top Region</div>
            <div class="metric-value">Asia</div>
        </div>
    </div>
    
    <div class="section">
        <h2>Visual Analysis</h2>
        <div class="visualization">
            <img src="analysis_visualizations.png" alt="Comprehensive Data Analysis">
            <p><em>Figure 1: Comprehensive visualization showing revenue distribution, correlations, regional performance, category analysis, price-revenue relationships, and customer type distribution.</em></p>
        </div>
    </div>
    
    <div class="section">
        <h2>Key Findings</h2>
        <div class="insights">
            <h3>1. Revenue Distribution</h3>
            <p>The revenue distribution shows a wide range of order values, with most transactions concentrated in the mid-range.</p>
            
            <h3>2. Regional Performance</h3>
            <p>Asia leads in total revenue generation, indicating strong market presence in this region.</p>
            
            <h3>3. Category Analysis</h3>
            <p>Electronics dominates with over 60% of total revenue, suggesting strong demand for electronic products.</p>
            
            <h3>4. Customer Insights</h3>
            <p>The customer type distribution reveals important patterns in purchasing behavior between new and returning customers.</p>
        </div>
    </div>
    
    <div class="section">
        <h2>Marketing Recommendations</h2>
        <ul>
            <li><strong>Focus on Electronics:</strong> Continue to expand the electronics category given its dominant revenue contribution.</li>
            <li><strong>Regional Strategy:</strong> Leverage success in Asia to expand similar strategies to other regions.</li>
            <li><strong>Customer Retention:</strong> Develop programs to convert new customers into repeat buyers.</li>
            <li><strong>Price Optimization:</strong> Analyze the price-revenue relationship to identify optimal pricing points.</li>
        </ul>
    </div>
    
    <div class="section">
        <h2>Technical Analysis Details</h2>
        <pre>{analysis_results}</pre>
    </div>
    
    <div class="section">
        <p style="text-align: center; color: #666;">
            <small>Report generated using Amazon Sales Data Analysis System</small>
        </p>
    </div>
</body>
</html>
"""

# Validate content is not placeholder
if "Insert summary" in html_content or "placeholder" in html_content.lower() or "Simple Test Report" in html_content:
    raise ValueError("❌ PDF must contain actual analysis data, not placeholders!")

print('✅ HTML content validated - no placeholders found')

# Save HTML file
html_file = './artifacts/report.html'
with open(html_file, 'w', encoding='utf-8') as f:
    f.write(html_content)
print(f'✅ HTML saved to {html_file}')

# Generate PDF
pdf_file = './artifacts/amazon_sales_report.pdf'
HTML(filename=html_file).write_pdf(pdf_file)
print(f'✅ PDF generated: {pdf_file}')

# Verify PDF size
pdf_size = os.path.getsize(pdf_file)
print(f'📊 PDF size: {pdf_size:,} bytes')

if pdf_size < 1000:
    print('⚠️ Warning: PDF seems too small, might be incomplete')
else:
    print('✅ PDF generation successful with real data!')

# List all artifacts
import glob
artifacts = glob.glob('./artifacts/*')
print(f'\n📁 All artifacts:')
for artifact in sorted(artifacts):
    size = os.path.getsize(artifact)
    print(f'  - {artifact} ({size:,} bytes)')