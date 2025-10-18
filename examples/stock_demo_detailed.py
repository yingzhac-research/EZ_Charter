"""
Stock Data Demo - Detailed Version with Code Comparison

Shows the actual code differences between V1 and V2
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow


def create_stock_data():
    """Create sample stock data for NVDA, TSLA, AAPL"""
    print("\n[DATA] Generating stock price data...")
    
    end_date = datetime(2025, 10, 1)
    dates = []
    for i in range(12):
        month_date = end_date - timedelta(days=30 * i)
        dates.append(month_date.replace(day=1))
    
    dates = sorted(dates)
    
    # Generate prices with trends
    nvda_base = 400
    nvda_trend = np.linspace(0, 200, 12)
    nvda_noise = np.random.normal(0, 20, 12)
    nvda_prices = nvda_base + nvda_trend + nvda_noise
    
    tsla_base = 250
    tsla_trend = np.linspace(0, -30, 12)
    tsla_noise = np.random.normal(0, 30, 12)
    tsla_prices = tsla_base + tsla_trend + tsla_noise
    
    aapl_base = 175
    aapl_trend = np.linspace(0, 30, 12)
    aapl_noise = np.random.normal(0, 8, 12)
    aapl_prices = aapl_base + aapl_trend + aapl_noise
    
    data = []
    for i, date in enumerate(dates):
        for ticker, prices in [('NVDA', nvda_prices), ('TSLA', tsla_prices), ('AAPL', aapl_prices)]:
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'month': date.strftime('%Y-%m'),
                'ticker': ticker,
                'close_price': round(prices[i], 2)
            })
    
    df = pd.DataFrame(data)
    output_path = Path(__file__).parent.parent / 'data' / 'stock_prices.csv'
    df.to_csv(output_path, index=False)
    
    print(f"  [OK] Generated {len(df)} records")
    print(f"  [OK] Saved to: {output_path}")
    
    return str(output_path)


def extract_code_from_tags(text):
    """Extract code from <execute_python> tags"""
    match = re.search(r"<execute_python>([\s\S]*?)</execute_python>", text)
    if match:
        return match.group(1).strip()
    return None


def show_code_diff(code_v1, code_v2):
    """Show differences between V1 and V2 code"""
    print("\n" + "="*70)
    print("CODE COMPARISON: V1 vs V2")
    print("="*70)
    
    v1_lines = code_v1.split('\n')
    v2_lines = code_v2.split('\n')
    
    print(f"\n[INFO] V1 has {len(v1_lines)} lines, V2 has {len(v2_lines)} lines")
    
    if code_v1 == code_v2:
        print("\n[WARNING] V1 and V2 code are IDENTICAL!")
        print("This means the reflection did not produce meaningful changes.")
    else:
        print("\n[CHANGES DETECTED]")
        print("\nShowing key differences...\n")
        
        # Simple line-by-line comparison
        max_lines = max(len(v1_lines), len(v2_lines))
        diff_count = 0
        
        for i in range(min(10, max_lines)):  # Show first 10 lines
            if i < len(v1_lines) and i < len(v2_lines):
                if v1_lines[i] != v2_lines[i]:
                    print(f"Line {i+1}:")
                    print(f"  V1: {v1_lines[i][:70]}")
                    print(f"  V2: {v2_lines[i][:70]}")
                    print()
                    diff_count += 1
        
        if diff_count == 0:
            print("First 10 lines are identical. Checking entire code...")
            # Check if there are differences later in the code
            for i in range(len(v1_lines)):
                if i >= len(v2_lines) or v1_lines[i] != v2_lines[i]:
                    print(f"Difference found at line {i+1}")
                    break


def main():
    print("\n" + "="*70)
    print("  Stock Chart Demo - Detailed Analysis")
    print("="*70)
    
    # 1. Generate data
    data_path = create_stock_data()
    
    # 2. Initialize workflow
    print("\n[SETUP] Initializing workflow...")
    
    try:
        workflow = ChartWorkflow(
            data_path=data_path,
            generation_model="gpt-4o-mini",
            reflection_model="gpt-4o",
            output_dir="outputs/charts"
        )
        print("  [OK] Workflow initialized")
        
    except Exception as e:
        print(f"\n[ERROR] Initialization failed: {e}")
        return
    
    # 3. Run workflow
    print("\n[WORKFLOW] Running chart generation...")
    print("This will take 30-60 seconds...\n")
    
    try:
        result = workflow.run(
            instruction="Create a line chart showing the monthly closing prices for NVDA, TSLA, and AAPL over the past 12 months. Use different colors for each stock and include a legend. Make sure the x-axis labels are clear and readable.",
            image_basename="stock_detailed"
        )
        
        # 4. Show detailed results
        print("\n" + "="*70)
        print("  DETAILED RESULTS")
        print("="*70)
        
        print("\n[V1] Initial Chart:")
        print(f"  Location: {result['chart_v1']}")
        
        print("\n[FEEDBACK] AI Reflection:")
        print(f"  {result['feedback']}")
        
        print("\n[V2] Improved Chart:")
        print(f"  Location: {result['chart_v2']}")
        
        # 5. Extract and compare code
        code_v1 = extract_code_from_tags(result['code_v1'])
        code_v2 = extract_code_from_tags(result['code_v2'])
        
        if code_v1 and code_v2:
            show_code_diff(code_v1, code_v2)
        
        # 6. Show full V2 code
        print("\n" + "="*70)
        print("FULL V2 CODE")
        print("="*70)
        print(code_v2)
        
        print("\n" + "="*70)
        print("Analysis complete!")
        print("="*70)
        
    except Exception as e:
        print(f"\n[ERROR] Workflow failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

