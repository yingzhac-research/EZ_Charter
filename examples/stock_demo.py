"""
Stock Data Demo - Chart Generation with NVDA, TSLA, AAPL

This script will:
1. Generate sample stock closing price data for past 12 months
2. Run the chart generation workflow
3. Compare initial and improved visualizations
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow


def create_stock_data():
    """Create sample stock data for NVDA, TSLA, AAPL (past 12 months)"""
    print("\n[DATA] Generating stock price data...")
    
    # Generate last 12 months, one entry per month
    end_date = datetime(2025, 10, 1)  # October 2025
    dates = []
    for i in range(12):
        month_date = end_date - timedelta(days=30 * i)
        dates.append(month_date.replace(day=1))
    
    dates = sorted(dates)  # Oldest to newest
    
    # Simulate realistic stock prices with trends
    # NVDA: High growth stock
    nvda_base = 400
    nvda_trend = np.linspace(0, 200, 12)  # Strong upward trend
    nvda_noise = np.random.normal(0, 20, 12)
    nvda_prices = nvda_base + nvda_trend + nvda_noise
    
    # TSLA: Volatile stock
    tsla_base = 250
    tsla_trend = np.linspace(0, -30, 12)  # Slight downward trend
    tsla_noise = np.random.normal(0, 30, 12)  # High volatility
    tsla_prices = tsla_base + tsla_trend + tsla_noise
    
    # AAPL: Stable growth
    aapl_base = 175
    aapl_trend = np.linspace(0, 30, 12)  # Steady upward trend
    aapl_noise = np.random.normal(0, 8, 12)  # Low volatility
    aapl_prices = aapl_base + aapl_trend + aapl_noise
    
    # Create DataFrame
    data = []
    for i, date in enumerate(dates):
        # Add one row per stock per month
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'month': date.strftime('%Y-%m'),
            'ticker': 'NVDA',
            'close_price': round(nvda_prices[i], 2)
        })
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'month': date.strftime('%Y-%m'),
            'ticker': 'TSLA',
            'close_price': round(tsla_prices[i], 2)
        })
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'month': date.strftime('%Y-%m'),
            'ticker': 'AAPL',
            'close_price': round(aapl_prices[i], 2)
        })
    
    df = pd.DataFrame(data)
    
    # Save to data directory
    output_path = Path(__file__).parent.parent / 'data' / 'stock_prices.csv'
    df.to_csv(output_path, index=False)
    
    print(f"  [OK] Generated {len(df)} stock price records")
    print(f"  [OK] Saved to: {output_path}")
    print(f"       Tickers: NVDA, TSLA, AAPL")
    print(f"       Period: {dates[0].strftime('%Y-%m')} to {dates[-1].strftime('%Y-%m')}")
    print(f"       Records per stock: 12 months")
    
    # Show sample data
    print("\n[SAMPLE] First few rows:")
    print(df.head(9).to_string(index=False))
    
    return str(output_path)


def main():
    """Run stock chart workflow"""
    
    print("\n" + "="*70)
    print("  Stock Chart Demo: NVDA, TSLA, AAPL (12 Months)")
    print("="*70)
    
    # 1. Generate stock data
    data_path = create_stock_data()
    
    # 2. Check .env file
    print("\n[CONFIG] Checking API key configuration...")
    env_file = Path(__file__).parent.parent / '.env'
    if not env_file.exists() or env_file.stat().st_size == 0:
        print("  [WARNING] .env file not found or empty")
        print("\nPlease create .env file with your API key:")
        print("  OPENAI_API_KEY=your_key_here")
        return
    else:
        print("  [OK] .env file found")
    
    # 3. Initialize workflow
    print("\n[SETUP] Initializing chart generation workflow...")
    
    try:
        workflow = ChartWorkflow(
            data_path=data_path,
            generation_model="gpt-4o-mini",
            reflection_model="gpt-4o",
            output_dir="outputs/charts"
        )
        print("  [OK] Workflow initialized")
        
        # Show data info
        info = workflow.get_dataframe_info()
        print(f"\n[DATA] Dataset overview:")
        print(f"  Shape: {info['shape'][0]} rows x {info['shape'][1]} columns")
        print(f"  Columns: {', '.join(info['columns'])}")
        
    except Exception as e:
        print(f"\n[ERROR] Initialization failed: {e}")
        return
    
    # 4. Run workflow
    print("\n" + "="*70)
    print("Starting workflow...")
    print("="*70)
    print("\nGenerating stock price comparison chart...")
    print("This will take 30-60 seconds...\n")
    
    try:
        # Run workflow with stock-specific instruction
        result = workflow.run(
            instruction="Create a line chart showing the monthly closing prices for NVDA, TSLA, and AAPL over the past 12 months. Use different colors for each stock and include a legend.",
            image_basename="stock_comparison"
        )
        
        # 5. Display results
        print("\n" + "="*70)
        print("  Workflow Complete!")
        print("="*70)
        
        print("\n[OK] V1 Chart Generated")
        print(f"  Location: {result['chart_v1']}")
        
        print("\n[FEEDBACK] AI Reflection:")
        print(f"  {result['feedback']}")
        
        if result.get('chart_v2'):
            print("\n[OK] V2 Chart Generated")
            print(f"  Location: {result['chart_v2']}")
        
        print("\n" + "="*70)
        print("Success! Check outputs/charts/ for the stock charts")
        print("="*70)
        
        print("\n[FILES] Generated:")
        print(f"  - {result['chart_v1']}")
        print(f"  - {result['chart_v2']}")
        
        print("\n[NEXT] Open the PNG files to compare V1 vs V2!")
        
    except Exception as e:
        print(f"\n[ERROR] Workflow execution failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] User cancelled execution")
    except Exception as e:
        print(f"\n[ERROR] Exception occurred: {e}")
        import traceback
        traceback.print_exc()

