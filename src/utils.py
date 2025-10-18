"""
Utility functions for the chart generation workflow
"""

import base64
import logging
from pathlib import Path
from typing import Any
import pandas as pd


def setup_logging(log_file: str = "outputs/logs/workflow.log", level=logging.INFO):
    """
    Setup logging configuration
    
    Args:
        log_file: Path to log file
        level: Logging level
    """
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )


def save_result_to_file(result: dict, output_path: str):
    """
    Save workflow result to a text file
    
    Args:
        result: Workflow result dictionary
        output_path: Path to save file
    """
    import json
    
    # Create simplified version for saving
    save_dict = {
        "success": result.get("success"),
        "feedback": result.get("feedback"),
        "chart_v1": result.get("chart_v1"),
        "chart_v2": result.get("chart_v2"),
        "execution_v1_success": result.get("execution_v1", {}).get("success"),
        "execution_v2_success": result.get("execution_v2", {}).get("success"),
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(save_dict, f, indent=2, ensure_ascii=False)


def print_result_summary(result: dict):
    """
    Print a formatted summary of workflow results
    
    Args:
        result: Workflow result dictionary
    """
    print("\n" + "="*60)
    print("WORKFLOW SUMMARY")
    print("="*60)
    
    if not result.get("success"):
        print(f"[FAILED] Workflow failed: {result.get('error')}")
        return
    
    print("[OK] V1 Chart Generated")
    print(f"  Location: {result['chart_v1']}")
    
    print("\n[FEEDBACK] Reflection Feedback:")
    print(f"  {result['feedback']}")
    
    if result.get('chart_v2'):
        print("\n[OK] V2 Chart Generated")
        print(f"  Location: {result['chart_v2']}")
    else:
        print("\n[FAILED] V2 Chart generation failed")
    
    print("="*60 + "\n")


def generate_default_instruction(df: pd.DataFrame) -> str:
    """
    Generate a smart default instruction based on data characteristics.
    
    Analyzes the dataframe structure and generates an appropriate chart instruction
    based on detected patterns (time series, grouping columns, numeric data, etc.)
    
    Args:
        df: pandas DataFrame to analyze
        
    Returns:
        str: Generated instruction for chart creation
    """
    columns = df.columns.tolist()
    n_rows = len(df)
    
    # Check for common patterns
    has_date = any('date' in col.lower() for col in columns)
    has_numeric = df.select_dtypes(include=['number']).columns.tolist()
    
    # Check for grouping columns (ticker, category, type, name, etc.)
    grouping_keywords = ['ticker', 'category', 'type', 'name', 'symbol', 'stock', 'product', 'region']
    grouping_col = None
    for col in columns:
        if any(keyword in col.lower() for keyword in grouping_keywords):
            grouping_col = col
            break
    
    # Generate instruction based on data structure
    if grouping_col and has_date and has_numeric:
        unique_groups = df[grouping_col].unique()
        if len(unique_groups) <= 10:  # Reasonable number for visualization
            groups_str = ', '.join(map(str, unique_groups[:5]))
            if len(unique_groups) > 5:
                groups_str += f", and {len(unique_groups) - 5} more"
            return f"Create a line chart showing {has_numeric[0]} over time for each {grouping_col} ({groups_str}). Use different colors for each {grouping_col} and include a legend."
    
    if has_date and len(has_numeric) > 0:
        return f"Create a line chart showing trends over time for the numeric columns"
    elif len(has_numeric) >= 2:
        return f"Create a chart comparing the relationship between numeric columns"
    else:
        return f"Create an appropriate visualization for this dataset with {n_rows} rows and columns: {', '.join(columns[:5])}"

