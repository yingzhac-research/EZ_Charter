"""
Quick Start Script - Run this to test the installation

This script:
1. Checks if dependencies are installed
2. Verifies API keys are configured
3. Runs a simple test workflow
4. Displays results
"""

import sys
from pathlib import Path


def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    
    required = [
        "pandas",
        "matplotlib",
        "openai",
        "anthropic",
        "dotenv"
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package if package != "dotenv" else "dotenv")
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies installed\n")
    return True


def check_api_keys():
    """Check if API keys are configured"""
    print("Checking API keys...")
    
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    openai_key = os.getenv("OPENAI_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not openai_key and not anthropic_key:
        print("  ✗ No API keys found")
        print("\n❌ Please create a .env file with at least one API key:")
        print("   OPENAI_API_KEY=your_key_here")
        print("   or")
        print("   ANTHROPIC_API_KEY=your_key_here")
        return False
    
    if openai_key:
        print(f"  ✓ OpenAI API key found (starts with {openai_key[:8]}...)")
    if anthropic_key:
        print(f"  ✓ Anthropic API key found (starts with {anthropic_key[:8]}...)")
    
    print("✓ API keys configured\n")
    return True


def check_data():
    """Check if sample data exists"""
    print("Checking data files...")
    
    data_file = Path("data/coffee_sales.csv")
    
    if not data_file.exists():
        print(f"  ✗ {data_file} not found")
        print("\n❌ Sample data file missing")
        return False
    
    print(f"  ✓ {data_file} found")
    print("✓ Data files present\n")
    return True


def run_test_workflow():
    """Run a simple test workflow"""
    print("Running test workflow...")
    print("(This will make API calls and may take 30-60 seconds)\n")
    
    try:
        from src.workflow import ChartWorkflow
        
        # Initialize workflow
        workflow = ChartWorkflow(
            data_path="data/coffee_sales.csv",
            generation_model="gpt-4o-mini",
            reflection_model="gpt-4o",
            output_dir="outputs/charts"
        )
        
        # Show data info
        info = workflow.get_dataframe_info()
        print(f"  📊 Loaded {info['shape'][0]} rows, {info['shape'][1]} columns")
        
        # Run workflow
        print("  🔄 Generating V1 chart...")
        result = workflow.run(
            instruction="Create a simple bar chart showing total sales by quarter",
            image_basename="quickstart_test"
        )
        
        if result['success']:
            print("  ✓ V1 chart generated")
            print(f"    {result['chart_v1']}")
            
            print(f"\n  💭 Reflection feedback:")
            print(f"    {result['feedback'][:100]}..." if len(result['feedback']) > 100 else f"    {result['feedback']}")
            
            if result.get('chart_v2'):
                print("\n  ✓ V2 chart generated")
                print(f"    {result['chart_v2']}")
            
            print("\n✓ Workflow completed successfully!\n")
            
            print("="*60)
            print("🎉 SUCCESS! Your installation is working correctly.")
            print("="*60)
            print("\nNext steps:")
            print("  1. Check the generated charts in outputs/charts/")
            print("  2. Run: python examples/basic_usage.py")
            print("  3. Read: docs/USER_GUIDE.md")
            print("\n")
            
            return True
        else:
            print(f"\n❌ Workflow failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error running workflow: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function"""
    print("\n" + "="*60)
    print("M2 Charter - Quick Start Check")
    print("="*60 + "\n")
    
    # Run checks
    if not check_dependencies():
        sys.exit(1)
    
    if not check_api_keys():
        sys.exit(1)
    
    if not check_data():
        sys.exit(1)
    
    # Ask before running workflow (costs money)
    print("="*60)
    response = input("Run test workflow? This will make API calls (y/n): ")
    
    if response.lower() != 'y':
        print("\nSkipping test workflow.")
        print("\nYou can run it later with: python quick_start.py")
        print("Or try the examples: python examples/basic_usage.py")
        sys.exit(0)
    
    print()
    
    # Run test
    if run_test_workflow():
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()

