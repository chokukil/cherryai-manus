#!/usr/bin/env python3
"""Test script for mandatory visualization generation"""

import os
import sys
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime

# Clean artifacts directory
os.makedirs('./artifacts', exist_ok=True)

print('🔥 Testing MANDATORY visualization generation...')
print('='*60)

# Load the data
df = pd.read_csv('./data/Amazon_Sale_Report.csv')
print(f'✅ Loaded data: {df.shape[0]} rows, {df.shape[1]} columns')
print(f'Columns: {df.columns.tolist()[:5]}...')

# Convert date column
df['Date'] = pd.to_datetime(df['Date'])

# Create mandatory visualizations
fig = plt.figure(figsize=(18, 12))

# Plot 1: Distribution Analysis (MANDATORY)
ax1 = plt.subplot(2, 3, 1)
ax1.hist(df['Revenue'], bins=30, edgecolor='black', alpha=0.7, color='skyblue')
ax1.set_title('Revenue Distribution Analysis', fontsize=14, fontweight='bold')
ax1.set_xlabel('Revenue ($)')
ax1.set_ylabel('Frequency')
ax1.grid(True, alpha=0.3)

# Plot 2: Correlation Heatmap (MANDATORY)
ax2 = plt.subplot(2, 3, 2)
correlation_matrix = df.select_dtypes(include=[np.number]).corr()
sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm', ax=ax2)
ax2.set_title('Variable Correlation Matrix', fontsize=14, fontweight='bold')

# Plot 3: Category Analysis - Regional Sales (MANDATORY)
ax3 = plt.subplot(2, 3, 3)
region_sales = df.groupby('Region')['Revenue'].sum().sort_values()
ax3.bar(range(len(region_sales)), region_sales.values, color='lightcoral')
ax3.set_xticks(range(len(region_sales)))
ax3.set_xticklabels(region_sales.index, rotation=45, ha='right')
ax3.set_title('Regional Sales Analysis', fontsize=14, fontweight='bold')
ax3.set_xlabel('Region')
ax3.set_ylabel('Total Revenue ($)')

# Plot 4: Category Performance
ax4 = plt.subplot(2, 3, 4)
category_sales = df.groupby('Category')['Revenue'].sum().sort_values(ascending=False).head(10)
ax4.barh(range(len(category_sales)), category_sales.values, color='steelblue')
ax4.set_yticks(range(len(category_sales)))
ax4.set_yticklabels(category_sales.index)
ax4.set_title('Top 10 Categories by Revenue', fontsize=14, fontweight='bold')
ax4.set_xlabel('Total Revenue ($)')

# Plot 5: Price vs Revenue Scatter
ax5 = plt.subplot(2, 3, 5)
ax5.scatter(df['Price'], df['Revenue'], alpha=0.6, s=20, c='purple')
ax5.set_title('Price vs Revenue Relationship', fontsize=14, fontweight='bold')
ax5.set_xlabel('Price ($)')
ax5.set_ylabel('Revenue ($)')
ax5.grid(True, alpha=0.3)

# Plot 6: Customer Type Distribution Pie Chart
ax6 = plt.subplot(2, 3, 6)
customer_counts = df['Customer_Type'].value_counts()
ax6.pie(customer_counts.values, labels=customer_counts.index, autopct='%1.1f%%', startangle=90)
ax6.set_title('Customer Type Distribution', fontsize=14, fontweight='bold')

# Final layout adjustment
plt.suptitle('Amazon Sales Data Analysis - Comprehensive Visualization', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()

# MANDATORY: Save to artifacts
output_path = './artifacts/analysis_visualizations.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f'✅ [VISUALIZATION COMPLETE] Generated 6 analysis charts')
print(f'📊 Saved to: {output_path}')

# Generate all_results.txt
results_content = f'''
==================================================
## Analysis Stage: Amazon Sales Data Analysis
## Execution Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
--------------------------------------------------
Result Description: 
Comprehensive analysis of Amazon sales data with 6 visualizations generated.
Total Revenue: ${df['Revenue'].sum():.2f}
Number of Orders: {len(df)}
Top Category: {category_sales.index[0]} (${category_sales.values[0]:.2f})
Top Region: {region_sales.index[-1]}
--------------------------------------------------
Generated Files:
- ./artifacts/analysis_visualizations.png : Comprehensive visualization with 6 charts
==================================================
'''

with open('./artifacts/all_results.txt', 'w') as f:
    f.write(results_content)
print('✅ Results saved to ./artifacts/all_results.txt')

# List all generated artifacts
import glob
artifacts = glob.glob('./artifacts/*')
print(f'\n📁 Generated artifacts:')
for artifact in artifacts:
    size = os.path.getsize(artifact)
    print(f'  - {artifact} ({size:,} bytes)')