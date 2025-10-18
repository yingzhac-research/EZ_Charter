"""
Basic usage example of the Chart Generation Workflow

This script demonstrates how to use the ChartWorkflow class
to generate and improve data visualizations using the reflection pattern.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow
from src.utils import print_result_summary, save_result_to_file


def main():
    """Run a basic chart generation workflow"""
    
    print("=" * 60)
    print("Chart Generation Workflow - Basic Example")
    print("=" * 60)
    
    # Initialize workflow
    workflow = ChartWorkflow(
        data_path="data/coffee_sales.csv",
        generation_model="gpt-4o-mini",
        reflection_model="gpt-4o",
        output_dir="outputs/charts"
    )
    
    # Show data info
    print("\n📊 Dataset Information:")
    info = workflow.get_dataframe_info()
    print(f"  Shape: {info['shape']}")
    print(f"  Columns: {', '.join(info['columns'])}")
    
    # Run workflow
    print("\n🚀 Starting workflow...")
    result = workflow.run(
        instruction="Create a plot comparing Q1 coffee sales in 2024 and 2025",
        image_basename="coffee_sales_comparison"
    )
    
    # Display results
    print_result_summary(result)
    
    # Save results to file
    save_result_to_file(result, "outputs/logs/last_result.json")
    print("💾 Results saved to outputs/logs/last_result.json")
    
    return result


if __name__ == "__main__":
    try:
        result = main()
        
        # Exit with appropriate code
        if result.get("success"):
            sys.exit(0)
        else:
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

