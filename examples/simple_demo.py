"""
Simple Demo - Chart Generation with AI Reflection

This script will:
1. Generate sample sales data
2. Run the complete chart generation workflow
3. Show V1 vs V2 improvements
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow
from src.utils import print_result_summary


def create_sample_data():
    """Create sample sales data"""
    print("\n[DATA] Generating sample data...")
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Generate dates for Q1 2024 and 2025
    dates_2024_q1 = pd.date_range('2024-01-01', '2024-03-31', freq='D')
    dates_2025_q1 = pd.date_range('2025-01-01', '2025-03-31', freq='D')
    dates = list(dates_2024_q1) + list(dates_2025_q1)
    
    # Coffee types
    coffee_types = ['Latte', 'Espresso', 'Cappuccino', 'Americano', 'Mocha']
    
    # Generate daily sales records
    data = []
    for date in dates:
        # 5-15 transactions per day
        n_transactions = np.random.randint(5, 15)
        
        for _ in range(n_transactions):
            coffee = np.random.choice(coffee_types)
            price = np.random.uniform(3.0, 6.0)
            cash_type = np.random.choice(['card', 'cash'], p=[0.7, 0.3])
            
            data.append({
                'date': date.strftime('%m/%d/%y'),
                'time': f"{np.random.randint(7, 20):02d}:{np.random.randint(0, 60):02d}",
                'cash_type': cash_type,
                'card': 'VISA' if cash_type == 'card' else '',
                'price': round(price, 2),
                'coffee_name': coffee
            })
    
    df = pd.DataFrame(data)
    
    # Save to data directory
    output_path = Path(__file__).parent.parent / 'data' / 'sample_sales.csv'
    df.to_csv(output_path, index=False)
    
    print(f"  [OK] Generated {len(df)} sales records")
    print(f"  [OK] Saved to: {output_path}")
    print(f"       Date range: 2024 Q1 and 2025 Q1")
    print(f"       Coffee types: {', '.join(coffee_types)}")
    
    return str(output_path)


def main():
    """Run demo workflow"""
    
    print("\n" + "="*70)
    print("  Simple Demo: Chart Generation with AI Reflection")
    print("="*70)
    
    # 1. Generate sample data
    data_path = create_sample_data()
    
    # 2. Check .env file
    print("\n[CONFIG] Checking API key configuration...")
    env_file = Path(__file__).parent.parent / '.env'
    if not env_file.exists() or env_file.stat().st_size == 0:
        print("  [WARNING] .env file not found or empty")
        print("\nPlease create .env file with your API key:")
        print("  OPENAI_API_KEY=your_key_here")
        print("  or")
        print("  ANTHROPIC_API_KEY=your_key_here")
        print("\nThen run this script again.")
        return
    else:
        print("  [OK] .env file found")
    
    # 3. Initialize workflow
    print("\n[SETUP] Initializing chart generation workflow...")
    print("  Generation model: gpt-4o-mini (fast and economical)")
    print("  Reflection model: gpt-4o (powerful vision analysis)")
    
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
        print(f"  Columns: {', '.join(info['columns'][:8])}...")
        
    except Exception as e:
        print(f"\n[ERROR] Initialization failed: {e}")
        print("\nPossible causes:")
        print("  1. API key configuration error")
        print("  2. Network connection issue")
        print("  3. Missing dependencies")
        return
    
    # 4. Run workflow
    print("\n" + "="*70)
    print("Starting workflow...")
    print("="*70)
    print("\nThis will take 30-60 seconds (making 2 AI calls):")
    print("  Step 1: Generate initial chart code")
    print("  Step 2: Analyze chart and generate improvements")
    print("\nPlease wait...\n")
    
    try:
        # Run workflow
        result = workflow.run(
            instruction="Create a bar chart comparing Q1 coffee sales between 2024 and 2025",
            image_basename="demo_sales_comparison"
        )
        
        # 5. Display results
        print("\n" + "="*70)
        print("  Workflow Complete!")
        print("="*70)
        
        print_result_summary(result)
        
        # Additional details
        print("\n[OUTPUT] Generated files:")
        print(f"  V1 (initial): {result['chart_v1']}")
        print(f"  V2 (improved): {result['chart_v2']}")
        
        print("\n[FEEDBACK] AI reflection:")
        print(f"  {result['feedback']}")
        
        print("\n" + "="*70)
        print("Success! Check outputs/charts/ for generated charts")
        print("="*70)
        
        print("\n[NEXT STEPS]")
        print("  1. View both charts and compare improvements")
        print("  2. Try modifying the instruction parameter")
        print("  3. Check examples/basic_usage.py for more")
        
    except Exception as e:
        print(f"\n[ERROR] Workflow execution failed: {e}")
        print("\nDebugging tips:")
        print("  1. Check error details above")
        print("  2. Verify API key has sufficient quota")
        print("  3. Review outputs/logs/workflow.log for details")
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

