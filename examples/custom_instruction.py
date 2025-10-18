"""
Example: Custom chart instructions

Shows how to use different instructions and models
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow
from src.utils import print_result_summary


def main():
    """Run workflow with custom instructions"""
    
    # Example 1: Sales by payment type
    print("\n" + "="*60)
    print("Example 1: Sales by Payment Type")
    print("="*60)
    
    workflow1 = ChartWorkflow(
        data_path="data/coffee_sales.csv",
        generation_model="gpt-4o-mini",
        reflection_model="gpt-4o"
    )
    
    result1 = workflow1.run(
        instruction="Create a pie chart showing the distribution of sales between card and cash payments",
        image_basename="payment_distribution"
    )
    
    print_result_summary(result1)
    
    # Example 2: Monthly trends
    print("\n" + "="*60)
    print("Example 2: Monthly Sales Trends")
    print("="*60)
    
    workflow2 = ChartWorkflow(
        data_path="data/coffee_sales.csv",
        generation_model="gpt-4o-mini",
        reflection_model="gpt-4o"
    )
    
    result2 = workflow2.run(
        instruction="Create a line chart showing monthly revenue trends for 2024 and 2025",
        image_basename="monthly_trends"
    )
    
    print_result_summary(result2)
    
    # Example 3: Top products
    print("\n" + "="*60)
    print("Example 3: Top Coffee Products")
    print("="*60)
    
    workflow3 = ChartWorkflow(
        data_path="data/coffee_sales.csv",
        generation_model="gpt-4o-mini",
        reflection_model="gpt-4o"
    )
    
    result3 = workflow3.run(
        instruction="Create a horizontal bar chart showing the top 10 coffee products by total revenue",
        image_basename="top_products"
    )
    
    print_result_summary(result3)


if __name__ == "__main__":
    main()

