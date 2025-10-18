# M2 Charter — Agentic Chart Generation with Reflection

A production‑ready implementation of the reflection pattern for automated data‑visualization generation and improvement using Large Language Models (LLMs).

## Overview

This project demonstrates an agentic AI workflow that:
1. Generates matplotlib code from natural‑language instructions (V1)
2. Executes the code to produce the initial chart
3. Reflects on the chart with a vision‑capable LLM
4. Improves the visualization based on the feedback (V2)

## Key Features

- Unified LLM interface (OpenAI + Anthropic)
- Reflection pattern: V1 → feedback → V2
- Safe code execution: basic / safe / docker options
- Token usage & cost summary: per‑call logs and a timestamped JSON report in `outputs/logs/`
- Modular architecture: agents, executor, workflow
- Easy to use: CLI or Python API

## Project Structure

```
M2_charter/
  src/
    agents.py               # CodeGenerator, Reflector, DataLoader
    code_executor.py        # Basic executor
    code_executor_safe.py   # AST validation, import whitelist
    code_executor_docker.py # Docker‑isolated executor
    llm_client.py           # Unified OpenAI/Anthropic client
    logging_config.py       # Colored console + file logger
    utils.py                # Helpers
    workflow.py             # Orchestrates V1 → reflect → V2

  data/                     # Place your CSV files here
  outputs/
    charts/                 # Generated chart images
    logs/                   # Run logs + token summaries

  examples/                 # Usage examples
  tests/                    # Basic tests
  config.yaml               # Defaults (models, paths)
  requirements.txt          # Python dependencies
```

## Installation

1) Install dependencies

```bash
pip install -r requirements.txt
```

2) Set API keys in `.env` (root folder)

```bash
# .env
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key   # optional
```

Note: `.env` is listed in `.gitignore` to avoid committing secrets.

## Quick Start

### CLI (recommended)

```bash
# Let the model infer a reasonable chart
uv run main.py data/coffee_sales.csv

# A brief instruction (leave room for creativity)
uv run main.py data/coffee_sales.csv -i "Create a grouped bar chart comparing key metrics by category."

# Choose the output directory
uv run main.py data/coffee_sales.csv -i "Create a line chart of trends over time." -o outputs/charts
```

Default models (overridable via CLI):
- Generation (CodeGen): `gpt-5-mini`
- Reflection (Vision): `gpt-5`

### Python API

```python
from src.workflow import ChartWorkflow

workflow = ChartWorkflow(
    data_path="data/coffee_sales.csv",
    generation_model="gpt-5-mini",
    reflection_model="gpt-5"
)

result = workflow.run(
    instruction="Create a plot comparing Q1 coffee sales in 2024 and 2025",
    image_basename="sales_comparison"
)

print(result['chart_v1'])
print(result['feedback'])
print(result['chart_v2'])
```

## Token Usage & Cost Tracking

- Each LLM call logs a `[TOKENS]` line (step/model/input/output tokens).
- After the run, a summary JSON is written to `outputs/logs/token_summary_YYYYMMDD_HHMMSS.json`:
  - Per‑call tokens with estimated cost (USD, Standard tier prices per 1M tokens)
  - Totals: `input_tokens`, `output_tokens`, `cost_total_usd`

Note: Cost estimates are for reference only; your provider’s billing is authoritative.

## Data Format

The workflow accepts arbitrary CSVs. Example (included):

```csv
date,time,cash_type,card,price,coffee_name
1/1/24,8:30,card,VISA,4.5,Latte
1/1/24,9:15,cash,,3.0,Espresso
```

You can also use a “long” table (synthetic Apple product data for chart testing):

```csv
quarter,product,units_m,notes
2024Q4,iPhone,86.5,synthetic
2024Q4,iPad,18.7,synthetic
2024Q4,MacBook,7.1,synthetic
2025Q1,iPhone,58.1,synthetic
2025Q1,iPad,15.1,synthetic
2025Q1,MacBook,6.0,synthetic
...
```

Instruction tip (avoid column mismatches):
- "Create a grouped bar chart using column 'quarter' (x), grouping by 'product', and plotting 'units_m' (millions)."

## Supported Models

### Code generation (text‑only)
- `gpt-5-mini` (default)
- `gpt-5`
- Others: `gpt-4o-mini`, `gpt-3.5-turbo`, `claude-3-haiku`

### Reflection (vision‑capable)
- `gpt-5` (default)
- Others: `gpt-4o`, `gpt-4-turbo`, `claude-3-5-sonnet`, `claude-3-opus`

## Advanced Usage

### Custom data loading

```python
from src.agents import DataLoader
df = DataLoader.load_csv("your_data.csv")
```

### Access workflow components

```python
workflow = ChartWorkflow(...)
generator = workflow.generator
reflector = workflow.reflector
executor  = workflow.executor
info = workflow.get_dataframe_info()
print(info['columns'])
```

### Error handling

```python
result = workflow.run(instruction="...")
if not result['success']:
    print("Error:", result['error'])
    print("Details:", result['details'])
else:
    print("Success!", result['chart_v1'], result['chart_v2'])
```

## Troubleshooting

### Common pitfalls
- "no products found" on the chart: the model likely filtered to values/columns that don’t exist (e.g., searching for `Mac` while the data has `MacBook`). In your instruction, name the actual columns/values, e.g., column `product` contains `iPhone/iPad/MacBook`, and the metric column is `units_m`.

### API key issues
- Ensure `.env` exists with valid keys
- Verify credits/quota

### Code execution failures
- See `outputs/logs/workflow.log` for details
- Verify the CSV columns
- Make the instruction specific (name columns/values)
- For quick diagnosis, print executed code:
  - `result['execution_v1']['code']` / `result['execution_v2']['code']`
  - Look for fallback branches that draw text when data is empty (e.g., `plt.text('no products found')`)

### Chart quality issues
- Try different reflection models
- Provide a more detailed instruction
- Confirm the V1 chart was generated correctly

## Examples

See `examples/` for:
- `basic_usage.py`: single‑chart workflow
- `custom_instruction.py`: multiple charts with different instructions

## Contributing

This is an educational/demonstration project. Feel free to:
- Extend with new agents
- Add support for other visualization libraries
- Implement additional reflection rounds (V3, V4, …)

## License

MIT License — See the original notebook/course references for context.

## Acknowledgments

Based on agentic AI course material demonstrating the reflection pattern for automated chart improvement.

## Contact

For questions, see this README, the `docs/` directory, and examples.

