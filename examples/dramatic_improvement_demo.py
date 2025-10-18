"""
Dramatic Improvement Demo - Forces more visible changes

This demo uses intentionally poor instructions for V1
so that V2 can make dramatic improvements
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow


def create_complex_stock_data():
    """Create richer stock data with volumes and volatility"""
    print("\n[DATA] Generating complex stock data...")
    
    from datetime import datetime, timedelta
    
    end_date = datetime(2025, 10, 1)
    dates = []
    for i in range(12):
        month_date = end_date - timedelta(days=30 * i)
        dates.append(month_date.replace(day=1))
    dates = sorted(dates)
    
    np.random.seed(42)
    
    data = []
    for i, date in enumerate(dates):
        # NVDA - high growth
        nvda_price = 400 + 200 * (i/11) + np.random.normal(0, 20)
        nvda_volume = 50000000 + np.random.normal(0, 10000000)
        
        # TSLA - volatile
        tsla_price = 250 - 30 * (i/11) + np.random.normal(0, 30)
        tsla_volume = 80000000 + np.random.normal(0, 20000000)
        
        # AAPL - stable
        aapl_price = 175 + 30 * (i/11) + np.random.normal(0, 8)
        aapl_volume = 60000000 + np.random.normal(0, 5000000)
        
        for ticker, price, volume in [
            ('NVDA', nvda_price, nvda_volume),
            ('TSLA', tsla_price, tsla_volume),
            ('AAPL', aapl_price, aapl_volume)
        ]:
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'month': date.strftime('%Y-%m'),
                'ticker': ticker,
                'close_price': round(price, 2),
                'volume': int(abs(volume)),
                'month_return': round(np.random.uniform(-15, 15), 2),
                'volatility': round(np.random.uniform(10, 40), 2)
            })
    
    df = pd.DataFrame(data)
    output_path = Path(__file__).parent.parent / 'data' / 'stock_complex.csv'
    df.to_csv(output_path, index=False)
    
    print(f"  [OK] Generated {len(df)} records with volume and volatility")
    print(f"  [OK] Saved to: {output_path}")
    
    return str(output_path)


def main():
    print("\n" + "="*70)
    print("  Dramatic Improvement Demo")
    print("="*70)
    
    # Create complex data
    data_path = create_complex_stock_data()
    
    # Initialize workflow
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
        print(f"\n[ERROR] Failed: {e}")
        return
    
    # Run with intentionally vague instruction
    print("\n[WORKFLOW] Running with basic instruction...")
    print("(V1 will be basic, giving V2 room for major improvements)\n")
    
    try:
        result = workflow.run(
            # Intentionally vague to allow dramatic improvement
            instruction="Show stock price data for NVDA, TSLA, and AAPL",
            image_basename="dramatic"
        )
        
        print("\n" + "="*70)
        print("  RESULTS")
        print("="*70)
        
        print("\n[V1] Basic chart:")
        print(f"  {result['chart_v1']}")
        
        print("\n[FEEDBACK] AI identified these issues:")
        print(f"  {result['feedback']}")
        
        print("\n[V2] Dramatically improved chart:")
        print(f"  {result['chart_v2']}")
        
        print("\n[TIP] V2 should show MUCH better visualization!")
        print("  - Better chart type")
        print("  - Clearer labels")
        print("  - More professional appearance")
        
    except Exception as e:
        print(f"\n[ERROR] Workflow failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

