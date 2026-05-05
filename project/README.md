# 配水系统改造优化项目 (WDS Retrofit Optimization)

基于NECF物理信息图神经网络的配水管网改造方案快速评估与优化框架

## 📋 项目概述

本项目将训练好的NECF代理模型应用于配水系统改造优化问题，实现：
- **快速方案评估**：使用NECF模型替代EPANET进行快速水力仿真（加速50-200倍）
- **优化闭环**：嵌入遗传算法进行多目标优化（成本、压力约束）
- **EPANET复核**：对优选方案进行高保真验证
- **工程决策支持**：输出可执行的改造方案和性能分析

## 🎯 核心价值

**问题**：配水系统改造需要评估大量候选方案（数千到数万个），EPANET仿真速度慢（~2秒/次），导致优化过程耗时数小时到数天。

**解决方案**：使用NECF代理模型快速筛选（~20ms/次），将优化时间缩短到分钟级，同时保持工程可接受的精度。

## 📁 项目结构

```
project/
├── src/                          # 源代码
│   ├── surrogate/                # NECF代理模型接口
│   │   ├── necf_wrapper.py       # NECF模型封装
│   │   └── model_loader.py       # 模型加载工具
│   ├── optimization/             # 优化框架
│   │   ├── problem.py            # 优化问题定义
│   │   ├── objectives.py         # 目标函数
│   │   ├── constraints.py        # 约束条件
│   │   └── optimizer.py          # 优化器（NSGA-II）
│   └── evaluation/               # 评估模块
│       ├── epanet_checker.py     # EPANET复核
│       ├── solution_ranker.py    # 方案排序
│       └── metrics.py            # 评估指标
├── experiments/                  # 实验脚本
│   ├── exp_a_screening.py        # 实验A：候选方案筛选
│   ├── exp_b_optimization.py     # 实验B：优化闭环
│   ├── exp_c_robustness.py       # 实验C：鲁棒性测试
│   └── case_study.py             # 案例研究
├── configs/                      # 配置文件
│   ├── optimization_config.yaml  # 优化参数配置
│   └── network_config.yaml       # 管网配置
├── utils/                        # 工具函数
│   ├── solution_generator.py     # 候选方案生成
│   ├── visualization.py          # 可视化工具
│   └── data_loader.py            # 数据加载
├── results/                      # 实验结果
├── docs/                         # 文档
│   ├── EXPERIMENT_DESIGN.md      # 实验设计文档
│   ├── OPTIMIZATION_GUIDE.md     # 优化指南
│   └── API_REFERENCE.md          # API参考
├── requirements.txt              # 依赖包
└── README.md                     # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd /d/ppo/project
pip install -r requirements.txt
```

### 2. 运行实验A：候选方案筛选

```bash
python experiments/exp_a_screening.py --network hanoi --n_solutions 200
```

### 3. 运行实验B：优化闭环（核心实验）

```bash
python experiments/exp_b_optimization.py --network hanoi --method necf --generations 100
```

### 4. 查看结果

```bash
python utils/visualization.py --results results/exp_b_optimization/
```

## 📊 实验设计

### 实验A：候选方案快速筛选
- **目标**：验证NECF作为方案筛选器的有效性
- **方法**：生成200个随机改造方案，对比NECF和EPANET的排序一致性
- **指标**：Top-k重合率、计算时间、加速比

### 实验B：优化闭环（最重要）
- **目标**：证明NECF可以嵌入优化循环
- **方法**：使用NSGA-II优化，对比NECF版和EPANET版
- **指标**：优化时间、最优解质量、Pareto前沿

### 实验C：鲁棒性测试
- **目标**：评估优化方案在不确定性下的表现
- **方法**：在不同需求波动场景下测试方案性能
- **指标**：平均性能、最坏场景性能

## 🎯 优化问题定义

### 决策变量
- **管径改造**：选择哪些管段进行扩径（离散变量）
- **管径大小**：新管径尺寸（离散变量，从标准管径库选择）

### 目标函数
1. **成本最小化**（主要目标）
   ```
   Cost = Σ (管段长度 × 单位成本 × 管径系数)
   ```

2. **压力约束满足**（次要目标/约束）
   ```
   Penalty = Σ max(0, P_min - P_node)²
   ```

### 约束条件
- 预算约束：总成本 ≤ 预算上限
- 压力约束：所有节点压力 ≥ 最小压力要求
- 物理约束：质量守恒、能量守恒（通过NECF物理残差评估）

## 📈 预期结果

| 指标 | EPANET版 | NECF版 | 改进 |
|------|----------|--------|------|
| 优化时间 | ~2-4小时 | ~2-5分钟 | **50-100倍加速** |
| 最优解质量 | 基准 | 差距<5% | 工程可接受 |
| 方案可行性 | 100% | >95% | 高可靠性 |

## 🔧 技术栈

- **深度学习**：PyTorch, PyTorch Geometric
- **优化算法**：pymoo (NSGA-II)
- **水力仿真**：WNTR (EPANET接口)
- **数据处理**：NumPy, Pandas
- **可视化**：Matplotlib, Plotly, NetworkX

## 📝 使用示例

```python
from src.optimization.optimizer import WDSOptimizer
from src.surrogate.necf_wrapper import NECFSurrogate

# 加载NECF模型
surrogate = NECFSurrogate(model_path='../nec/checkpoints/best_model.pt')

# 定义优化问题
optimizer = WDSOptimizer(
    network='hanoi',
    surrogate=surrogate,
    objectives=['cost', 'pressure_penalty'],
    budget=1000000,
    min_pressure=30.0
)

# 运行优化
results = optimizer.optimize(
    algorithm='nsga2',
    pop_size=100,
    n_gen=100
)

# 获取Pareto最优解
pareto_solutions = results.get_pareto_front()

# EPANET复核
verified_solutions = optimizer.verify_with_epanet(pareto_solutions[:10])
```

## 📖 文档

- [实验设计详细说明](docs/EXPERIMENT_DESIGN.md)
- [优化问题建模指南](docs/OPTIMIZATION_GUIDE.md)
- [API参考文档](docs/API_REFERENCE.md)

## 🎓 论文相关

本项目支持论文第4章和第5章的实验：
- **第4章**：基于代理模型的优化方法
- **第5章**：实验B（优化闭环）、实验C（鲁棒性）、案例研究

## 📧 联系方式

如有问题，请查看文档或提交Issue。

## 📄 许可证

MIT License
