# User Guide

## Getting Started

### Installation

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Setup API keys**

Create a `.env` file:
```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### Your First Chart

```python
from src.workflow import ChartWorkflow

# Initialize
workflow = ChartWorkflow(
    data_path="data/coffee_sales.csv",
    generation_model="gpt-4o-mini",
    reflection_model="gpt-4o"
)

# Run
result = workflow.run(
    instruction="Create a bar chart of Q1 sales by product"
)

# Check results
print(f"Chart V1: {result['chart_v1']}")
print(f"Feedback: {result['feedback']}")
print(f"Chart V2: {result['chart_v2']}")
```

## Understanding the Workflow

### What Happens Behind the Scenes

1. **Code Generation**: LLM reads your instruction and data schema, generates matplotlib code
2. **Execution**: Code runs to create first chart (V1)
3. **Reflection**: Vision LLM analyzes the chart image and suggests improvements
4. **Improvement**: LLM generates better code based on feedback
5. **Final Chart**: Improved code runs to create V2

### Example Output

**Instruction**: "Compare Q1 sales in 2024 vs 2025"

**V1 Chart**: Basic bar chart (automatically generated)

**Feedback**: "The chart lacks clear labels and the colors are not distinct. Consider adding data labels and improving the legend."

**V2 Chart**: Enhanced chart with better labels, colors, and legend

## Writing Good Instructions

### Best Practices

1. **Be specific about the chart type**
   - Good: "Create a horizontal bar chart..."
   - Bad: "Show the data..."

2. **Specify what to compare/show**
   - Good: "Compare Q1 sales between 2024 and 2025"
   - Bad: "Show sales"

3. **Mention key features**
   - Good: "Create a line chart with monthly trends, include a legend"
   - Bad: "Make a chart"

### Examples

#### Sales Comparison
```python
result = workflow.run(
    instruction="Create a grouped bar chart comparing Q1 coffee sales "
                "between 2024 and 2025, grouped by coffee type"
)
```

#### Trend Analysis
```python
result = workflow.run(
    instruction="Create a line chart showing daily revenue trends "
                "for January 2024, with a 7-day moving average"
)
```

#### Distribution
```python
result = workflow.run(
    instruction="Create a pie chart showing the distribution of "
                "payment methods (card vs cash) for all transactions"
)
```

#### Top Products
```python
result = workflow.run(
    instruction="Create a horizontal bar chart of the top 10 "
                "coffee products by total revenue, sorted descending"
)
```

## Choosing Models

### Code Generation Models

**Fast & Cost-Effective**:
- `gpt-4o-mini` (recommended)
- `gpt-3.5-turbo`
- `claude-3-haiku`

**High Quality**:
- `gpt-4o`
- `claude-3-5-sonnet`

### Reflection Models

**Recommended** (need vision capability):
- `gpt-4o` (best balance)
- `gpt-4-turbo`
- `claude-3-5-sonnet` (most detailed feedback)
- `claude-3-opus` (highest quality)

### Model Selection Strategy

```python
# Budget-conscious: fast generation, good reflection
workflow = ChartWorkflow(
    generation_model="gpt-4o-mini",
    reflection_model="gpt-4o"
)

# High quality: best models for both
workflow = ChartWorkflow(
    generation_model="gpt-4o",
    reflection_model="claude-3-5-sonnet"
)

# Experimental: mix and match
workflow = ChartWorkflow(
    generation_model="claude-3-haiku",
    reflection_model="gpt-4o"
)
```

## Working with Your Data

### Data Requirements

Your CSV should have:
- Column headers
- Numeric columns for values to plot
- Optional: date/time columns for time series

### Data Preprocessing

The workflow automatically:
- Converts date columns to datetime
- Derives year, quarter, month from dates
- Handles basic type inference

### Custom Data Loading

```python
from src.agents import DataLoader
import pandas as pd

# Basic loading
df = DataLoader.load_csv("your_data.csv")

# Custom preprocessing
df = pd.read_csv("your_data.csv")
df['custom_field'] = df['field1'] + df['field2']

# Use with workflow (pass to agents directly)
from src.agents import CodeGeneratorAgent

generator = CodeGeneratorAgent()
code = generator.generate(
    instruction="Create chart...",
    dataframe=df,
    output_path="chart.png"
)
```

## Understanding Results

### Result Dictionary Structure

```python
result = {
    "success": True,                    # Overall success
    "code_v1": "<execute_python>...</execute_python>",  # Initial code
    "chart_v1": "outputs/charts/chart_v1.png",         # V1 image path
    "execution_v1": {
        "success": True,
        "code": "...",                  # Extracted code
        "error": None
    },
    "feedback": "The chart needs...",   # Reflection feedback
    "code_v2": "<execute_python>...</execute_python>",  # Improved code
    "chart_v2": "outputs/charts/chart_v2.png",         # V2 image path
    "execution_v2": {
        "success": True,
        "code": "...",
        "error": None
    }
}
```

### Checking for Errors

```python
result = workflow.run(instruction="...")

# Check overall success
if not result['success']:
    print(f"Workflow failed: {result.get('error')}")
    exit(1)

# Check V1 execution
if not result['execution_v1']['success']:
    print(f"V1 failed: {result['execution_v1']['error']}")

# Check V2 execution
if not result['execution_v2']['success']:
    print(f"V2 failed: {result['execution_v2']['error']}")
    # V1 still succeeded, so you have one chart
```

### Saving Results

```python
from src.utils import save_result_to_file, print_result_summary

# Pretty print
print_result_summary(result)

# Save to JSON
save_result_to_file(result, "outputs/logs/result.json")
```

## Advanced Usage

### Using Individual Components

#### Just Generate Code
```python
from src.agents import CodeGeneratorAgent
import pandas as pd

df = pd.read_csv("data.csv")
generator = CodeGeneratorAgent(model="gpt-4o-mini")

code = generator.generate(
    instruction="Create a bar chart",
    dataframe=df,
    output_path="chart.png"
)
print(code)
```

#### Just Execute Code
```python
from src.code_executor import CodeExecutor

executor = CodeExecutor()
result = executor.execute(
    code_with_tags=code,
    dataframe=df
)

if result['success']:
    print("Chart created!")
else:
    print(f"Error: {result['error']}")
```

#### Just Reflect
```python
from src.agents import ReflectorAgent

reflector = ReflectorAgent(model="gpt-4o")
feedback, improved_code = reflector.reflect(
    chart_path="chart_v1.png",
    original_code=code_v1,
    instruction="Create bar chart...",
    dataframe=df,
    output_path="chart_v2.png"
)
print(f"Feedback: {feedback}")
```

### Batch Processing

```python
instructions = [
    "Create a bar chart of sales by product",
    "Create a line chart of daily revenue",
    "Create a pie chart of payment types"
]

results = []
for i, instruction in enumerate(instructions):
    result = workflow.run(
        instruction=instruction,
        image_basename=f"chart_{i}"
    )
    results.append(result)

# Process results
for i, result in enumerate(results):
    print(f"\nChart {i}:")
    print(f"  V1: {result['chart_v1']}")
    print(f"  V2: {result['chart_v2']}")
    print(f"  Feedback: {result['feedback']}")
```

### Custom Output Locations

```python
workflow = ChartWorkflow(
    data_path="data/sales.csv",
    generation_model="gpt-4o-mini",
    reflection_model="gpt-4o",
    output_dir="my_charts"  # Custom directory
)

result = workflow.run(
    instruction="...",
    image_basename="sales_2024_q1"  # Custom filename
)
# Charts saved as:
# - my_charts/sales_2024_q1_v1.png
# - my_charts/sales_2024_q1_v2.png
```

## Troubleshooting

### Common Issues

#### "No module named 'src'"

**Solution**: Run from project root or add to path:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
```

#### "API key not found"

**Solution**: Ensure `.env` file exists with valid keys:
```bash
# Check if .env exists
ls -la .env

# Check contents (don't share!)
cat .env
```

#### "V1 execution failed"

**Possible causes**:
1. LLM generated invalid Python code
2. DataFrame doesn't have expected columns
3. Missing matplotlib imports

**Solution**: Check logs and V1 code:
```python
if not result['execution_v1']['success']:
    print("Code that failed:")
    print(result['execution_v1']['code'])
    print("\nError:")
    print(result['execution_v1']['error'])
```

#### "V2 execution failed but V1 succeeded"

**This is OK!** You still have V1 chart. The reflection might have generated invalid improvements.

**Solution**: Use V1 chart or try again with different reflection model.

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

workflow = ChartWorkflow(...)
result = workflow.run(...)
```

Check log file:
```bash
cat outputs/logs/workflow.log
```

## Performance Tips

### Speed Optimization

1. **Use faster models for generation**
   ```python
   generation_model="gpt-4o-mini"  # Faster than gpt-4o
   ```

2. **Parallel processing** (if doing multiple charts)
   ```python
   from concurrent.futures import ThreadPoolExecutor
   
   with ThreadPoolExecutor(max_workers=3) as executor:
       futures = [
           executor.submit(workflow.run, instruction)
           for instruction in instructions
       ]
       results = [f.result() for f in futures]
   ```

3. **Skip reflection** (if you just need quick charts)
   ```python
   # Just use the generator + executor
   code = generator.generate(instruction, df)
   executor.execute(code, df)
   ```

### Cost Optimization

1. **Use mini models**: `gpt-4o-mini` costs ~60x less than `gpt-4o`
2. **Cache results**: Save and reuse previous results
3. **Batch similar requests**: Process multiple related charts together

## Examples Directory

Check `examples/` for complete working examples:

- `basic_usage.py`: Simple single chart
- `custom_instruction.py`: Multiple charts with different types

Run them:
```bash
python examples/basic_usage.py
python examples/custom_instruction.py
```

## Next Steps

- Read [Architecture Documentation](ARCHITECTURE.md) for technical details
- Explore the example notebooks
- Experiment with different instructions and models
- Integrate into your own projects

## Getting Help

If you encounter issues:
1. Check this guide
2. Review logs in `outputs/logs/`
3. Read error messages carefully
4. Try with simpler instructions first
5. Verify your data format

