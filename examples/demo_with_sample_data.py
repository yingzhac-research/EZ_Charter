"""
简单演示 - 使用生成的示例数据

这个脚本会：
1. 生成简单的销售数据
2. 运行完整的图表生成工作流
3. 展示V1和V2的改进对比
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow
from src.utils import print_result_summary


def create_sample_data():
    """创建示例销售数据"""
    print("\n📊 生成示例数据...")
    
    # 设置随机种子以获得可重现的结果
    np.random.seed(42)
    
    # 生成日期范围（2024和2025年第一季度）
    dates_2024_q1 = pd.date_range('2024-01-01', '2024-03-31', freq='D')
    dates_2025_q1 = pd.date_range('2025-01-01', '2025-03-31', freq='D')
    dates = list(dates_2024_q1) + list(dates_2025_q1)
    
    # 咖啡类型
    coffee_types = ['Latte', 'Espresso', 'Cappuccino', 'Americano', 'Mocha']
    
    # 生成每天的销售记录
    data = []
    for date in dates:
        # 每天生成5-15笔交易
        n_transactions = np.random.randint(5, 15)
        
        for _ in range(n_transactions):
            coffee = np.random.choice(coffee_types)
            price = np.random.uniform(3.0, 6.0)
            cash_type = np.random.choice(['card', 'cash'], p=[0.7, 0.3])
            
            data.append({
                'date': date.strftime('%m/%d/%y'),
                'time': f"{np.random.randint(7, 20):02d}:{np.random.randint(0, 60):02d}",
                'cash_type': cash_type,
                'card': 'VISA' if cash_type == 'card' else '',
                'price': round(price, 2),
                'coffee_name': coffee
            })
    
    df = pd.DataFrame(data)
    
    # 保存到data目录
    output_path = Path(__file__).parent.parent / 'data' / 'sample_sales.csv'
    df.to_csv(output_path, index=False)
    
    print(f"✓ 生成了 {len(df)} 条销售记录")
    print(f"✓ 数据保存到: {output_path}")
    print(f"  - 日期范围: 2024 Q1 和 2025 Q1")
    print(f"  - 咖啡类型: {', '.join(coffee_types)}")
    
    return str(output_path)


def main():
    """运行演示工作流"""
    
    print("\n" + "="*70)
    print("  简单演示：图表生成与AI反思改进")
    print("="*70)
    
    # 1. 生成示例数据
    data_path = create_sample_data()
    
    # 2. 检查.env文件
    print("\n🔑 检查API密钥配置...")
    env_file = Path(__file__).parent.parent / '.env'
    if not env_file.exists() or env_file.stat().st_size == 0:
        print("⚠️  警告: .env 文件不存在或为空")
        print("\n请创建 .env 文件并添加你的API密钥:")
        print("  OPENAI_API_KEY=your_key_here")
        print("  或")
        print("  ANTHROPIC_API_KEY=your_key_here")
        print("\n然后重新运行此脚本。")
        return
    else:
        print("✓ .env 文件已找到")
    
    # 3. 初始化工作流
    print("\n🚀 初始化图表生成工作流...")
    print("  - 生成模型: gpt-4o-mini (快速且经济)")
    print("  - 反思模型: gpt-4o (强大的视觉分析)")
    
    try:
        workflow = ChartWorkflow(
            data_path=data_path,
            generation_model="gpt-4o-mini",
            reflection_model="gpt-4o",
            output_dir="outputs/charts"
        )
        print("✓ 工作流初始化成功")
        
        # 显示数据信息
        info = workflow.get_dataframe_info()
        print(f"\n📈 数据概览:")
        print(f"  - 数据形状: {info['shape'][0]} 行 x {info['shape'][1]} 列")
        print(f"  - 列名: {', '.join(info['columns'][:8])}...")
        
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}")
        print("\n可能的原因:")
        print("  1. API密钥配置错误")
        print("  2. 网络连接问题")
        print("  3. 依赖包未安装")
        return
    
    # 4. 运行工作流
    print("\n" + "="*70)
    print("开始运行工作流...")
    print("="*70)
    print("\n这将需要30-60秒，因为要调用AI模型两次：")
    print("  ① 生成初始图表代码")
    print("  ② 分析图表并生成改进版本")
    print("\n请稍候...\n")
    
    try:
        # 运行工作流
        result = workflow.run(
            instruction="创建一个柱状图，对比2024年和2025年第一季度的咖啡销售总额",
            image_basename="demo_sales_comparison"
        )
        
        # 5. 显示结果
        print("\n" + "="*70)
        print("  工作流完成！")
        print("="*70)
        
        print_result_summary(result)
        
        # 额外的详细信息
        print("\n📁 生成的文件:")
        print(f"  V1 (初始版本): {result['chart_v1']}")
        print(f"  V2 (改进版本): {result['chart_v2']}")
        
        print("\n💡 反思反馈:")
        print(f"  {result['feedback']}")
        
        print("\n" + "="*70)
        print("✨ 成功！你可以在 outputs/charts/ 目录查看生成的图表")
        print("="*70)
        
        print("\n🎯 下一步:")
        print("  1. 查看生成的两个图表，对比改进效果")
        print("  2. 尝试修改 instruction 参数生成不同类型的图表")
        print("  3. 试试 examples/basic_usage.py 了解更多用法")
        
    except Exception as e:
        print(f"\n❌ 工作流执行失败: {e}")
        print("\n调试提示:")
        print("  1. 检查错误信息中的具体原因")
        print("  2. 确认API密钥有足够的额度")
        print("  3. 查看 outputs/logs/workflow.log 获取详细日志")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断执行")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()

