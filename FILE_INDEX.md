# Project File Index

Quick reference guide to all files in the M2 Charter project.

## 📖 Documentation Files

| File | Purpose | When to Read |
|------|---------|--------------|
| `README.md` | Main project documentation | Start here |
| `GETTING_STARTED.md` | 5-minute quick start guide | After README |
| `IMPLEMENTATION_COMPLETE.md` | Project completion summary | For overview |
| `PROJECT_SUMMARY.md` | Detailed refactoring notes | For technical details |
| `CHANGELOG.md` | Version history | For changes |
| `FILE_INDEX.md` | This file - file reference | For navigation |

### Detailed Guides (`docs/`)

| File | Purpose | When to Read |
|------|---------|--------------|
| `docs/USER_GUIDE.md` | Comprehensive usage guide | For detailed usage |
| `docs/ARCHITECTURE.md` | Technical architecture | For developers |

## 💻 Source Code (`src/`)

| File | Lines | Purpose | Key Classes/Functions |
|------|-------|---------|---------------------|
| `src/__init__.py` | 20 | Package initialization | Exports main classes |
| `src/llm_client.py` | 170 | LLM API interface | `LLMClient` |
| `src/agents.py` | 180 | Agent implementations | `CodeGeneratorAgent`, `ReflectorAgent`, `DataLoader` |
| `src/code_executor.py` | 80 | Code execution | `CodeExecutor` |
| `src/workflow.py` | 130 | Workflow orchestration | `ChartWorkflow` |
| `src/utils.py` | 60 | Utility functions | `save_result_to_file`, `print_result_summary` |

## 📝 Examples (`examples/`)

| File | Purpose | What It Shows |
|------|---------|---------------|
| `examples/basic_usage.py` | Simple single-chart workflow | Basic API usage |
| `examples/custom_instruction.py` | Multiple chart types | Advanced usage patterns |

## 🧪 Tests (`tests/`)

| File | Purpose | Tests |
|------|---------|-------|
| `tests/test_workflow.py` | Test suite | Data loading, code extraction, validation, workflow init |

## ⚙️ Configuration Files

| File | Purpose | Format |
|------|---------|--------|
| `config.yaml` | Project configuration | YAML |
| `requirements.txt` | Python dependencies | Text |
| `.env` | API keys (not committed) | Text |
| `.env.example` | Environment template | Text |

## 🚀 Utility Scripts

| File | Purpose | Usage |
|------|---------|-------|
| `quick_start.py` | Installation validator | `python quick_start.py` |

## 📊 Data Files (`data/`)

| File | Purpose | Size |
|------|---------|------|
| `data/coffee_sales.csv` | Sample dataset | 3638 rows |

## 📂 Output Directories

| Directory | Purpose | Auto-created |
|-----------|---------|--------------|
| `outputs/charts/` | Generated charts | Yes |
| `outputs/logs/` | Log files | Yes |

## 📜 Original Files (For Reference)

| File | Purpose | Status |
|------|---------|--------|
| `M2_UGL_1.ipynb` | Original notebook | Reference only |
| `M2_UGL_1.py` | Notebook export | Reference only |
| `utils.py` (root) | Original utils | Replaced by `src/utils.py` |

---

## File Reading Order for New Users

### Quick Start Path (15 minutes)
1. `README.md` - Project overview
2. `GETTING_STARTED.md` - Quick setup
3. `examples/basic_usage.py` - See it in action

### Comprehensive Path (1 hour)
1. `README.md` - Overview
2. `IMPLEMENTATION_COMPLETE.md` - What was built
3. `docs/USER_GUIDE.md` - Detailed usage
4. `examples/` - All examples
5. `src/` - Source code

### Developer Path (2 hours)
1. `README.md` - Overview
2. `PROJECT_SUMMARY.md` - Refactoring details
3. `docs/ARCHITECTURE.md` - Technical design
4. `src/` - Read all source files
5. `tests/test_workflow.py` - Understand tests

---

## File Dependency Map

```
User Entry Points:
├── README.md
├── GETTING_STARTED.md
└── quick_start.py

↓

Examples:
├── examples/basic_usage.py
└── examples/custom_instruction.py

↓

Core Package (src/):
├── workflow.py (imports agents, executor)
│   ├── agents.py (imports llm_client)
│   │   └── llm_client.py
│   └── code_executor.py
└── utils.py

↓

Configuration:
├── config.yaml
└── .env

↓

Outputs:
├── outputs/charts/*.png
└── outputs/logs/*.log
```

---

## Quick File Lookups

### "I want to..."

**...get started quickly**
→ `GETTING_STARTED.md`

**...understand the API**
→ `README.md` (API Reference section)

**...see usage examples**
→ `examples/basic_usage.py`

**...learn advanced usage**
→ `docs/USER_GUIDE.md`

**...understand the architecture**
→ `docs/ARCHITECTURE.md`

**...understand what changed**
→ `PROJECT_SUMMARY.md`

**...add a new feature**
→ `docs/ARCHITECTURE.md` (Extension Points section)

**...troubleshoot an error**
→ `docs/USER_GUIDE.md` (Troubleshooting section)

**...run tests**
→ `tests/test_workflow.py`

**...configure the project**
→ `config.yaml`

---

## File Size Summary

| Category | Files | Total Lines |
|----------|-------|-------------|
| Source Code | 6 | ~640 |
| Documentation | 8 | ~2200 |
| Examples | 2 | ~150 |
| Tests | 1 | ~100 |
| **Total** | **17** | **~3090** |

---

## File Maintenance

### Frequently Updated
- `src/*.py` - Core logic
- `config.yaml` - Configuration
- `examples/*.py` - Examples

### Occasionally Updated
- Documentation files
- Tests

### Rarely Updated
- `requirements.txt`
- `quick_start.py`

---

*Last updated: October 18, 2025*

