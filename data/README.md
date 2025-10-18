# Data Directory

This directory is for storing data files used by the workflow.

## Expected Files

- `coffee_sales.csv` - Sample coffee sales dataset

## Notes

If the sample data file is missing, you can:

1. **Use your own data**: Place any CSV file here and update the `data_path` parameter in your code
2. **Copy from archive**: The original `coffee_sales.csv` may be in the project archive

## Data Format

The workflow expects CSV files with any structure. Date columns are automatically parsed and enriched with year, quarter, and month fields.

Example:
```csv
date,time,cash_type,card,price,coffee_name
1/1/24,8:30,card,VISA,4.5,Latte
1/1/24,9:15,cash,,3.0,Espresso
```

## Usage

```python
from src.workflow import ChartWorkflow

workflow = ChartWorkflow(
    data_path="data/your_data.csv",  # Point to your data file
    generation_model="gpt-4o-mini",
    reflection_model="gpt-4o"
)
```

