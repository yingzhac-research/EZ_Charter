"""
Command-line interface argument parsing
"""

import argparse


def parse_args():
    """
    Parse command line arguments for the chart generation CLI.
    
    Returns:
        argparse.Namespace: Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Generate charts with AI reflection pattern",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  uv run main.py data/stock_prices.csv
  uv run main.py data.csv --instruction "Create a line chart showing trends"
  uv run main.py data.csv --gen-model gpt-4o-mini --ref-model claude-3-5-sonnet
  uv run main.py data.csv -o my_charts/
        """
    )
    
    # Required argument
    parser.add_argument(
        'data_file',
        type=str,
        help='Path to CSV data file'
    )
    
    # Optional arguments
    parser.add_argument(
        '--instruction',
        '-i',
        type=str,
        default=None,
        help='Chart generation instruction (default: auto-generated based on data)'
    )
    
    parser.add_argument(
        '--gen-model',
        type=str,
        default='gpt-5-mini',
        help='Model for code generation (default: gpt-5-mini)'
    )
    
    parser.add_argument(
        '--ref-model',
        type=str,
        default='gpt-5',
        help='Model for reflection (default: gpt-5)'
    )
    
    parser.add_argument(
        '--output-dir',
        '-o',
        type=str,
        default='outputs/charts',
        help='Output directory for charts (default: outputs/charts)'
    )
    
    return parser.parse_args()

