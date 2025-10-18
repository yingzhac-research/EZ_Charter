# Getting Started with M2 Charter

## 5-Minute Quick Start

### Step 1: Check Your Setup
```bash
python quick_start.py
```

This will verify:
- All dependencies are installed
- API keys are configured
- Sample data is available

### Step 2: Run Your First Workflow

```python
from src.workflow import ChartWorkflow

# Initialize
workflow = ChartWorkflow(
    data_path="data/coffee_sales.csv",
    generation_model="gpt-4o-mini",
    reflection_model="gpt-4o"
)

# Generate chart with automatic improvement
result = workflow.run(
    instruction="Create a bar chart comparing Q1 sales in 2024 vs 2025"
)

# View results
print(f"Initial chart: {result['chart_v1']}")
print(f"Improved chart: {result['chart_v2']}")
print(f"Improvement feedback: {result['feedback']}")
```

### Step 3: Explore Examples
```bash
# Basic usage
python examples/basic_usage.py

# Multiple chart types
python examples/custom_instruction.py
```

## What Just Happened?

The workflow:
1. Generated Python code from your instruction
2. Created an initial chart (V1)
3. Used AI vision to critique the chart
4. Generated improved code based on feedback
5. Created an enhanced chart (V2)

## Next Steps

- **Read the User Guide**: `docs/USER_GUIDE.md` for detailed usage
- **Explore Components**: Use agents individually for custom workflows
- **Experiment**: Try different instructions and models
- **Extend**: Add your own agents or workflow steps

## Common Tasks

### Use Different Models
```python
workflow = ChartWorkflow(
    data_path="data.csv",
    generation_model="claude-3-haiku",    # Faster generation
    reflection_model="gpt-4o"              # Strong reflection
)
```

### Process Your Own Data
```python
workflow = ChartWorkflow(data_path="your_data.csv", ...)
result = workflow.run("Your chart instruction")
```

### Save Results
```python
from src.utils import save_result_to_file, print_result_summary

print_result_summary(result)
save_result_to_file(result, "results.json")
```

## Troubleshooting

- **API Error**: Check your `.env` file has valid API keys
- **Import Error**: Run from project root or add `src` to Python path
- **Code Execution Error**: Check the generated code in `result['code_v1']`

## Learn More

- [README.md](README.md) - Full project documentation
- [USER_GUIDE.md](docs/USER_GUIDE.md) - Detailed usage guide
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - Technical details
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Refactoring overview

## Need Help?

1. Check the logs: `outputs/logs/workflow.log`
2. Run tests: `python tests/test_workflow.py`
3. Review examples: `examples/` directory
4. Read the docs: `docs/` directory

Happy charting!

