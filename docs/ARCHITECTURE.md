# Architecture Documentation

## Overview

This document describes the architecture and design decisions behind the M2 Charter project.

## Design Principles

### 1. Separation of Concerns
Each module has a single, well-defined responsibility:
- `llm_client.py`: LLM communication
- `agents.py`: Business logic for different agents
- `code_executor.py`: Code execution
- `workflow.py`: Orchestration
- `utils.py`: Helper functions

### 2. Abstraction
The `LLMClient` provides a unified interface for different LLM providers (OpenAI, Anthropic), hiding implementation details.

### 3. Composability
Components can be used independently:
```python
# Use just the code executor
executor = CodeExecutor()
result = executor.execute(code, df)

# Use just the generator
generator = CodeGeneratorAgent()
code = generator.generate(instruction, df)
```

## Component Details

### LLMClient (`src/llm_client.py`)

**Responsibility**: Unified interface to multiple LLM providers

**Key Methods**:
- `call_text()`: Text-only requests
- `call_with_image()`: Multimodal requests (text + image)

**Design Decisions**:
- Single client handles both OpenAI and Anthropic
- Automatic provider detection based on model name
- Base64 encoding for image handling

### Agents (`src/agents.py`)

**Three Agent Types**:

1. **CodeGeneratorAgent**
   - Input: Instruction + DataFrame
   - Output: Python code with `<execute_python>` tags
   - Uses: Text-only LLM

2. **ReflectorAgent**
   - Input: Chart image + Original code + Instruction
   - Output: Feedback (JSON) + Improved code
   - Uses: Vision-capable LLM

3. **DataLoader**
   - Static utility for loading and preprocessing data
   - Derives date-related features automatically

### CodeExecutor (`src/code_executor.py`)

**Responsibility**: Safe execution of LLM-generated code

**Key Methods**:
- `extract_code()`: Parse `<execute_python>` tags
- `execute()`: Run code in controlled environment
- `validate_code()`: Syntax checking

**Safety Features**:
- Limited execution scope (only `df` variable available)
- Error catching and reporting
- No access to file system beyond specified output path

### Workflow (`src/workflow.py`)

**Responsibility**: Orchestrate the complete reflection loop

**Workflow Steps**:
```
1. Load Data → DataFrame
2. Generate V1 → Code
3. Execute V1 → Chart Image
4. Reflect → Feedback + V2 Code
5. Execute V2 → Improved Chart
6. Return Results
```

**State Management**:
- All intermediate artifacts stored in result dictionary
- Each step can fail independently
- Detailed execution logs

## Data Flow

```
User Instruction
    ↓
┌───────────────────────────────────┐
│ ChartWorkflow                     │
├───────────────────────────────────┤
│                                   │
│  ┌─────────────────────────────┐ │
│  │ 1. CodeGeneratorAgent       │ │
│  │    LLM: text-only           │ │
│  └─────────┬───────────────────┘ │
│            ↓ Code V1             │
│  ┌─────────────────────────────┐ │
│  │ 2. CodeExecutor             │ │
│  └─────────┬───────────────────┘ │
│            ↓ Chart V1 (image)    │
│  ┌─────────────────────────────┐ │
│  │ 3. ReflectorAgent           │ │
│  │    LLM: vision-capable      │ │
│  └─────────┬───────────────────┘ │
│            ↓ Feedback + Code V2  │
│  ┌─────────────────────────────┐ │
│  │ 4. CodeExecutor             │ │
│  └─────────┬───────────────────┘ │
│            ↓ Chart V2 (image)    │
└───────────────────────────────────┘
    ↓
Result Dictionary
```

## Error Handling

### Strategy
1. **Fail gracefully**: Errors don't crash the workflow
2. **Detailed reporting**: All errors logged with context
3. **Partial results**: V1 success even if V2 fails

### Error Types

```python
# API errors
try:
    response = client.call_text(...)
except Exception as e:
    logger.error(f"LLM call failed: {e}")

# Execution errors
result = executor.execute(code, df)
if not result['success']:
    logger.warning(f"Code execution failed: {result['error']}")

# Parsing errors (fallback mechanisms)
try:
    feedback = json.loads(response)
except:
    # Regex fallback
    feedback = extract_with_regex(response)
```

## Configuration

### Environment Variables
- API keys loaded via `python-dotenv`
- Stored in `.env` file (not committed)

### YAML Configuration
- Model selections
- Output paths
- Execution parameters

## Extension Points

### Adding New LLM Providers

```python
# In LLMClient
def call_text(self, model, prompt):
    if self._is_google(model):
        return self._call_google(model, prompt)
    elif self._is_anthropic(model):
        return self._call_anthropic(model, prompt)
    else:
        return self._call_openai(model, prompt)
```

### Adding New Agents

```python
# Create new agent class
class StyleOptimizer:
    def optimize(self, chart_path):
        # Custom optimization logic
        pass

# Use in workflow
class EnhancedWorkflow(ChartWorkflow):
    def __init__(self, ...):
        super().__init__(...)
        self.optimizer = StyleOptimizer()
    
    def run(self, ...):
        result = super().run(...)
        result['optimized'] = self.optimizer.optimize(result['chart_v2'])
        return result
```

### Multi-Round Reflection

```python
def run_multi_round(self, instruction, rounds=3):
    result = self.run(instruction)
    
    for i in range(rounds - 1):
        # Use V2 as new V1
        feedback, code_next = self.reflector.reflect(
            chart_path=result['chart_v2'],
            original_code=result['code_v2'],
            ...
        )
        result = self._execute_and_update(code_next, ...)
    
    return result
```

## Performance Considerations

### LLM Calls
- Most expensive operation
- Consider caching for identical requests
- Use faster models for generation, stronger for reflection

### Code Execution
- Fast (< 1 second typically)
- Matplotlib chart generation is the bottleneck

### File I/O
- Charts saved to disk for persistence
- Consider in-memory buffers for speed

## Security Considerations

### Code Execution Risks
1. **Limited scope**: Only DataFrame available
2. **No imports blocked**: LLM could generate malicious imports
3. **File system access**: Code can write to specified paths

### Recommendations for Production
1. Use sandboxed execution (containers, VMs)
2. Whitelist allowed imports
3. Validate generated code before execution
4. Rate limit LLM calls
5. Sanitize user inputs

## Testing Strategy

### Unit Tests
- Test individual components in isolation
- Mock LLM responses
- Test error handling

### Integration Tests
- Test full workflow with real API calls
- Verify file outputs
- Check result structure

### Example Test Structure
```python
def test_code_generator():
    generator = CodeGeneratorAgent(model="gpt-4o-mini")
    code = generator.generate("Create bar chart", df)
    
    assert "<execute_python>" in code
    assert "matplotlib" in code

def test_full_workflow():
    workflow = ChartWorkflow(...)
    result = workflow.run("Create chart")
    
    assert result['success']
    assert Path(result['chart_v1']).exists()
    assert result['feedback']
```

## Future Enhancements

1. **Async execution**: Run generation + reflection in parallel
2. **Chart comparison**: Side-by-side V1 vs V2 visualization
3. **Prompt templates**: Customizable prompt library
4. **Result caching**: Store and reuse previous results
5. **Web interface**: Streamlit/Gradio UI
6. **API endpoint**: FastAPI REST service
7. **Batch processing**: Process multiple instructions
8. **A/B testing**: Compare different models

