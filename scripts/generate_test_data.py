#!/usr/bin/env python3
"""
Generate test data for complex scenario testing.
Creates a realistic Amazon sales dataset similar to the original demo.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_amazon_sales_data():
    """Generate realistic Amazon sales data for testing"""
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Date range - 3 months of data
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 3, 31)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Product categories and items
    categories = ['Electronics', 'Clothing', 'Home & Kitchen', 'Books', 'Sports & Outdoors']
    
    products = {
        'Electronics': [
            'Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smart Watch',
            'Monitor', 'Keyboard', 'Mouse', 'Webcam', 'Speaker'
        ],
        'Clothing': [
            'T-Shirt', 'Jeans', 'Jacket', 'Dress', 'Shoes',
            'Hat', 'Socks', 'Sweater', 'Shorts', 'Belt'
        ],
        'Home & Kitchen': [
            'Blender', 'Coffee Maker', 'Toaster', 'Vacuum Cleaner', 'Air Fryer',
            'Microwave', 'Dishwasher', 'Lamp', 'Rug', 'Curtains'
        ],
        'Books': [
            'Fiction', 'Non-Fiction', 'Biography', 'Self-Help', 'Cookbook',
            'Textbook', 'Comics', 'Magazine', 'Children Book', 'Art Book'
        ],
        'Sports & Outdoors': [
            'Yoga Mat', 'Dumbbells', 'Running Shoes', 'Bicycle', 'Tennis Racket',
            'Basketball', 'Camping Tent', 'Hiking Backpack', 'Water Bottle', 'Fitness Tracker'
        ]
    }
    
    # Customer segments
    customer_types = ['New', 'Returning', 'Premium', 'Wholesale']
    
    # Regions
    regions = ['North America', 'Europe', 'Asia', 'South America', 'Australia']
    
    # Generate sales data
    data = []
    order_id = 10000
    
    for date in dates:
        # Number of transactions per day (varies by day of week)
        day_of_week = date.dayofweek
        if day_of_week in [5, 6]:  # Weekend
            num_transactions = np.random.randint(40, 80)
        else:  # Weekday
            num_transactions = np.random.randint(25, 60)
        
        for _ in range(num_transactions):
            order_id += 1
            category = np.random.choice(categories)
            product = np.random.choice(products[category])
            
            # Price based on category
            if category == 'Electronics':
                base_price = np.random.uniform(50, 2000)
            elif category == 'Clothing':
                base_price = np.random.uniform(15, 200)
            elif category == 'Home & Kitchen':
                base_price = np.random.uniform(20, 500)
            elif category == 'Books':
                base_price = np.random.uniform(5, 50)
            else:  # Sports & Outdoors
                base_price = np.random.uniform(10, 300)
            
            # Quantity (influenced by customer type)
            customer_type = np.random.choice(customer_types, p=[0.3, 0.4, 0.2, 0.1])
            if customer_type == 'Wholesale':
                quantity = np.random.randint(10, 50)
            elif customer_type == 'Premium':
                quantity = np.random.randint(1, 5)
            else:
                quantity = np.random.randint(1, 3)
            
            # Discount (seasonal and customer-based)
            if customer_type == 'Premium':
                discount = np.random.choice([5, 10, 15, 20], p=[0.2, 0.3, 0.3, 0.2])
            elif customer_type == 'Wholesale':
                discount = np.random.choice([10, 15, 20, 25], p=[0.2, 0.3, 0.3, 0.2])
            else:
                discount = np.random.choice([0, 5, 10, 15], p=[0.4, 0.3, 0.2, 0.1])
            
            # Calculate revenue
            price = round(base_price, 2)
            revenue = round(price * quantity * (1 - discount/100), 2)
            
            # Customer rating (influenced by discount and category)
            if discount >= 15:
                rating = round(np.random.uniform(4.0, 5.0), 1)
            else:
                rating = round(np.random.uniform(3.0, 5.0), 1)
            
            # Shipping days
            if customer_type == 'Premium':
                shipping_days = np.random.choice([1, 2], p=[0.7, 0.3])
            else:
                shipping_days = np.random.choice([2, 3, 5, 7], p=[0.3, 0.3, 0.3, 0.1])
            
            # Add record
            data.append({
                'Order_ID': f'ORD{order_id}',
                'Date': date,
                'Product': product,
                'Category': category,
                'Price': price,
                'Quantity': quantity,
                'Discount': discount,
                'Revenue': revenue,
                'Customer_Type': customer_type,
                'Region': np.random.choice(regions),
                'Rating': rating,
                'Shipping_Days': shipping_days,
                'Payment_Method': np.random.choice(['Credit Card', 'PayPal', 'Debit Card', 'Cash on Delivery']),
                'Return_Status': np.random.choice(['No', 'Yes'], p=[0.95, 0.05])
            })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Add some derived columns
    df['Month'] = df['Date'].dt.month
    df['Day_of_Week'] = df['Date'].dt.day_name()
    df['Is_Weekend'] = df['Date'].dt.dayofweek.isin([5, 6])
    
    return df

def generate_stock_data():
    """Generate stock market data for financial analysis testing"""
    
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
    dates = pd.date_range(start='2024-01-01', end='2024-03-31', freq='D')
    
    data = []
    for symbol in symbols:
        base_price = {
            'AAPL': 180,
            'GOOGL': 140,
            'MSFT': 380,
            'AMZN': 155,
            'TSLA': 250
        }[symbol]
        
        price = base_price
        for date in dates:
            # Simulate price movement
            daily_return = np.random.normal(0.001, 0.02)
            price = price * (1 + daily_return)
            
            volume = np.random.randint(10000000, 100000000)
            
            data.append({
                'Date': date,
                'Symbol': symbol,
                'Open': round(price * np.random.uniform(0.98, 1.02), 2),
                'High': round(price * np.random.uniform(1.01, 1.05), 2),
                'Low': round(price * np.random.uniform(0.95, 0.99), 2),
                'Close': round(price, 2),
                'Volume': volume
            })
    
    return pd.DataFrame(data)

def main():
    """Generate all test datasets"""
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Generate Amazon sales data
    print("Generating Amazon sales data...")
    sales_df = generate_amazon_sales_data()
    sales_df.to_csv('data/Amazon_Sale_Report.csv', index=False)
    print(f"✅ Created data/Amazon_Sale_Report.csv with {len(sales_df)} records")
    
    # Display sample statistics
    print("\nDataset Statistics:")
    print(f"- Date Range: {sales_df['Date'].min()} to {sales_df['Date'].max()}")
    print(f"- Total Orders: {len(sales_df)}")
    print(f"- Total Revenue: ${sales_df['Revenue'].sum():,.2f}")
    print(f"- Average Order Value: ${sales_df['Revenue'].mean():.2f}")
    print(f"- Categories: {', '.join(sales_df['Category'].unique())}")
    print(f"- Products: {sales_df['Product'].nunique()} unique products")
    
    # Generate stock data
    print("\nGenerating stock market data...")
    stock_df = generate_stock_data()
    stock_df.to_csv('data/Stock_Market_Data.csv', index=False)
    print(f"✅ Created data/Stock_Market_Data.csv with {len(stock_df)} records")
    
    print("\n✅ All test data generated successfully!")

if __name__ == "__main__":
    main()