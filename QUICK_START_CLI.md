# Quick Start - CLI Usage

## 最简单的使用方式

```bash
uv run main.py data.csv
```

就这么简单！会自动：
- ✅ 读取你的数据
- ✅ 智能生成图表指令
- ✅ 创建 V1 图表
- ✅ AI 反思并改进
- ✅ 创建 V2 图表
- ✅ 文件名包含时间戳（自动区分）

---

## 📊 输出示例

```
outputs/charts/
├── chart_20251018_034001_v1.png  ← 初始版本
└── chart_20251018_034001_v2.png  ← 改进版本
```

时间戳格式：`YYYYMMDD_HHMMSS`（年月日_时分秒）

---

## 🎯 使用方式

### 1. 基础用法（自动生成指令）

```bash
uv run main.py data/stock_prices.csv
```

程序会：
- 分析数据结构
- 自动生成合适的图表指令
- 创建时间序列图（如果有日期）或关系图（如果有多个数值列）

### 2. 自定义指令

```bash
uv run main.py data.csv --instruction "Create a bar chart comparing sales by region"
```

或使用短选项：
```bash
uv run main.py data.csv -i "Create a line chart showing monthly trends"
```

### 3. 选择不同模型

```bash
uv run main.py data.csv --gen-model gpt-4o-mini --ref-model claude-3-5-sonnet
```

**生成模型选项**：
- `gpt-4o-mini` (默认) - 快速且经济
- `gpt-4o` - 更强大
- `claude-3-haiku` - Anthropic 快速版

**反思模型选项**：
- `gpt-4o` (默认) - 平衡
- `gpt-4-turbo` - 更快
- `claude-3-5-sonnet` - 最详细的反馈
- `claude-3-opus` - 最高质量

### 4. 自定义输出目录

```bash
uv run main.py data.csv --output-dir my_charts
```

或使用短选项：
```bash
uv run main.py data.csv -o my_charts
```

### 5. 组合选项

```bash
uv run main.py data/sales.csv \
  --instruction "Create a stacked bar chart of quarterly sales by product" \
  --gen-model gpt-4o-mini \
  --ref-model claude-3-5-sonnet \
  --output-dir reports/charts
```

---

## 📝 完整示例

### 示例 1: 股票数据

```bash
uv run main.py data/stock_prices.csv
```

**输出**：
```
[INSTRUCTION] Auto-generated:
  Create a line chart showing trends over time for the numeric columns

[V1] outputs/charts/chart_20251018_034001_v1.png
[FEEDBACK] The original chart only plots 'close_price'...
[V2] outputs/charts/chart_20251018_034001_v2.png
```

### 示例 2: 销售数据（自定义指令）

```bash
uv run main.py data/sales.csv -i "Create a pie chart showing market share by product category"
```

### 示例 3: 使用不同模型

```bash
uv run main.py data.csv --gen-model gpt-4o --ref-model claude-3-5-sonnet
```

---

## 🎨 自动指令生成逻辑

程序会智能分析你的数据：

**如果有日期列 + 数值列**：
```
"Create a line chart showing trends over time for the numeric columns"
```

**如果有多个数值列（无日期）**：
```
"Create a chart comparing the relationship between numeric columns"
```

**其他情况**：
```
"Create an appropriate visualization for this dataset with X rows and columns: ..."
```

---

## ⚙️ 命令行选项参考

| 选项 | 短选项 | 默认值 | 说明 |
|------|--------|--------|------|
| `data_file` | - | **必需** | CSV 数据文件路径 |
| `--instruction` | `-i` | 自动生成 | 图表生成指令 |
| `--gen-model` | - | `gpt-4o-mini` | 代码生成模型 |
| `--ref-model` | - | `gpt-4o` | 反思模型 |
| `--output-dir` | `-o` | `outputs/charts` | 输出目录 |
| `--help` | `-h` | - | 显示帮助信息 |

---

## 🕒 时间戳说明

**格式**：`YYYYMMDD_HHMMSS`

**示例**：
- `20251018_034001` = 2025年10月18日 03:40:01
- `20251225_153045` = 2025年12月25日 15:30:45

**优点**：
- ✅ 按时间自动排序
- ✅ 永不覆盖旧文件
- ✅ 易于识别生成时间
- ✅ 跨平台兼容

---

## 🔍 查看生成的文件

```bash
# Windows PowerShell
Get-ChildItem outputs\charts\chart_*.png | Sort-Object LastWriteTime -Descending

# Linux/Mac
ls -lt outputs/charts/chart_*.png
```

或直接打开目录：
```bash
# Windows
explorer outputs\charts

# Mac
open outputs/charts

# Linux
xdg-open outputs/charts
```

---

## 💡 使用技巧

### 1. 快速测试
```bash
# 使用最小的 CSV 快速测试
uv run main.py data/small_sample.csv
```

### 2. 批量处理
```bash
# 处理多个文件（Windows PowerShell）
Get-ChildItem data\*.csv | ForEach-Object { uv run main.py $_.FullName }

# 处理多个文件（Linux/Mac）
for file in data/*.csv; do uv run main.py "$file"; done
```

### 3. 保留历史记录
所有图表都有时间戳，自动保留历史版本，无需担心覆盖！

### 4. 对比不同模型
```bash
# 运行1：使用 GPT-4
uv run main.py data.csv --ref-model gpt-4o

# 运行2：使用 Claude（几秒后）
uv run main.py data.csv --ref-model claude-3-5-sonnet

# 对比两次生成的图表质量
```

---

## ❓ 常见问题

### Q: 文件名太长了？
A: 可以自己重命名，或修改 `main.py` 中的 timestamp 格式

### Q: 想要更短的文件名？
A: 编辑 `main.py` 第42行：
```python
timestamp = datetime.now().strftime("%H%M%S")  # 只保留时分秒
```

### Q: 如何指定固定文件名？
A: 当前不支持，但可以修改 `main.py` 第146行：
```python
image_basename=f"my_chart"  # 固定名称（会覆盖！）
```

### Q: 多次运行会覆盖吗？
A: **不会！** 每次运行都有新的时间戳，所有文件都保留

### Q: 执行时间多长？
A: 通常 30-60 秒（取决于 AI 模型速度）

---

## 🚀 下一步

1. **试试自己的数据**：
   ```bash
   uv run main.py your_data.csv
   ```

2. **自定义指令**：
   ```bash
   uv run main.py your_data.csv -i "Your specific chart request"
   ```

3. **尝试不同模型**：
   ```bash
   uv run main.py your_data.csv --ref-model claude-3-5-sonnet
   ```

4. **查看生成的图表**：
   打开 `outputs/charts/` 目录

---

## 📚 更多资源

- **完整文档**: `README.md`
- **架构说明**: `docs/ARCHITECTURE.md`
- **用户指南**: `docs/USER_GUIDE.md`
- **示例代码**: `examples/` 目录

---

**就是这么简单！** 🎉

```bash
uv run main.py data.csv
```

一条命令，自动生成带时间戳的 V1 和 V2 图表！

