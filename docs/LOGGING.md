# Logging System Documentation

## Overview

The project now uses a centralized logging system instead of scattered `print()` statements, providing better organization, debugging capabilities, and output management.

## Architecture

### File Structure
```
src/
  logging_config.py    # New: Centralized logging configuration
main.py                # Refactored: Uses logger instead of print
```

### Key Components

#### 1. `WorkflowLogger` Class
**Location**: `src/logging_config.py`

**Features**:
- **Dual Output**: Console (colored) + File (timestamped)
- **Color Coding**: Different colors for different message types
- **Structured Tags**: [DATA], [TIME], [MODEL], [OK], [FAILED], [FEEDBACK]
- **Log Files**: Automatically saved to `outputs/logs/workflow_TIMESTAMP.log`

**Methods**:
- `header(title)` - Print major section header
- `section(title)` - Print section divider
- `data(msg)` - Log data-related info
- `time(msg)` - Log time info
- `model(msg)` - Log model info
- `instruction(msg, is_auto)` - Log instruction
- `success(msg)` - Log success message
- `failure(msg)` - Log failure message
- `feedback(msg)` - Log AI feedback
- `info(msg)` - Log general info
- `warning(msg)` - Log warning
- `error(msg)` - Log error
- `debug(msg)` - Log debug info

#### 2. Color Scheme

**Console Output**:
- **[DATA]**: Blue
- **[TIME]**: Cyan
- **[MODEL]**: Magenta
- **[OK]**: Bright Green
- **[FAILED]**: Bright Red
- **[FEEDBACK]**: Bright Yellow
- **INFO**: Green
- **WARNING**: Yellow
- **ERROR**: Red

**File Output**:
- Plain text with timestamps
- Format: `YYYY-MM-DD HH:MM:SS - logger_name - LEVEL - message`

## Usage

### In Main Script

```python
from src.logging_config import get_logger

# Initialize logger
logger = get_logger()

# Use structured logging methods
logger.header("Chart Generation with AI Reflection")
logger.data(f"Loading: {data_file}")
logger.time(f"Timestamp: {timestamp}")
logger.model(f"Generation: {model_name}")
logger.success("Workflow completed!")
logger.feedback(feedback_message)
logger.error("Something went wrong")
```

### In Other Modules

```python
from src.logging_config import get_logger

logger = get_logger()

# Log agent actions
logger.debug("Agent initialized")
logger.info("Processing request...")
logger.success("Request completed")
```

## Benefits

### Before (with print statements)
```python
print("\n" + "="*70)
print("  Chart Generation with AI Reflection")
print("="*70)
print(f"\n[DATA] Loading: {data_file}")
print(f"[TIME] Timestamp: {timestamp}")
```

**Problems**:
- ❌ No log files
- ❌ No timestamps
- ❌ Hard to filter/search
- ❌ No color coding
- ❌ No log levels
- ❌ Scattered throughout code

### After (with logger)
```python
logger.header("Chart Generation with AI Reflection")
logger.data(f"Loading: {data_file}")
logger.time(f"Timestamp: {timestamp}")
```

**Benefits**:
- ✅ Automatic log files with timestamps
- ✅ Color-coded console output
- ✅ Structured message format
- ✅ Easy to filter by level (DEBUG, INFO, WARNING, ERROR)
- ✅ Centralized configuration
- ✅ Professional appearance
- ✅ Better debugging capabilities

## Log Files

### Location
```
outputs/logs/workflow_YYYYMMDD_HHMMSS.log
```

### Example Content
```
2025-10-18 05:45:30 - chart_workflow - INFO - [DATA] Loading: data\stock_prices.csv
2025-10-18 05:45:30 - chart_workflow - INFO - [TIME] Timestamp: 20251018_054530
2025-10-18 05:45:30 - chart_workflow - INFO - [MODEL] Generation: gpt-4o-mini
2025-10-18 05:45:45 - chart_workflow - INFO - [OK] Workflow completed successfully!
2025-10-18 05:45:45 - chart_workflow - INFO - [FEEDBACK] AI reflection:
2025-10-18 05:45:45 - chart_workflow - INFO -   The chart looks good but could be improved...
```

## Configuration Options

### Custom Logger Instance
```python
from src.logging_config import WorkflowLogger

# Create custom logger
logger = WorkflowLogger(name="my_workflow", log_dir="my_logs")
```

### Change Log Level
```python
logger.logger.setLevel(logging.DEBUG)  # Show debug messages
logger.logger.setLevel(logging.WARNING)  # Only warnings and errors
```

### Disable Colors
If colors don't display correctly on your system, you can modify `ColoredFormatter` or use the file output.

## Future Enhancements

### Potential Improvements
1. **Agent-specific logging**: Track each agent's actions separately
2. **Performance metrics**: Log execution time for each step
3. **Log rotation**: Automatically archive old logs
4. **JSON output**: Structured logs for parsing/analysis
5. **Log levels per module**: Fine-grained control
6. **Remote logging**: Send logs to external services

### Example: Agent Logging
```python
class CodeGeneratorAgent:
    def __init__(self):
        self.logger = get_logger()
    
    def generate(self, instruction):
        self.logger.debug(f"Agent: Generating code for: {instruction[:50]}...")
        # ... generation logic ...
        self.logger.success("Agent: Code generated successfully")
```

## Migration Guide

### Step 1: Import Logger
```python
from src.logging_config import get_logger
logger = get_logger()
```

### Step 2: Replace Print Statements

**Old**:
```python
print(f"[ERROR] {message}")
```

**New**:
```python
logger.error(message)
```

### Step 3: Use Structured Methods

**Old**:
```python
print("\n" + "="*70)
print("  Section Title")
print("="*70)
```

**New**:
```python
logger.section("Section Title")
```

## Troubleshooting

### Colors Not Showing
- Windows: Use Windows Terminal or enable ANSI support
- Check: `outputs/logs/` for plain-text logs

### Duplicate Output
- Multiple loggers initialized
- Solution: Use singleton `get_logger()`

### Log Files Growing Large
- Implement log rotation
- Manually clean old logs from `outputs/logs/`

## Summary

The new logging system provides:
- 📊 **Better visibility**: Color-coded, structured output
- 🔍 **Better debugging**: Timestamped file logs
- 🏗️ **Better architecture**: Centralized, reusable
- 📈 **Better maintenance**: Easy to extend and modify

**Code Quality**: 
- ✅ No print statements in main.py
- ✅ Professional logging
- ✅ Easy to debug
- ✅ Production-ready

