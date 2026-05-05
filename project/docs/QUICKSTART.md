# 配水系统改造优化快速入门指南

## 🚀 5分钟快速开始

### 1. 安装依赖

```bash
cd /d/ppo/project
pip install -r requirements.txt
```

### 2. 运行实验A（候选方案筛选）

```bash
cd experiments
python exp_a_screening.py --network hanoi --n_solutions 200
```

**预期输出**：
- 评估200个方案
- NECF时间：~4秒
- EPANET时间：~400秒
- 加速比：~100x
- Top-10重合率：~75%

### 3. 运行实验B（优化闭环）

```bash
python exp_b_optimization.py --network hanoi --pop_size 50 --n_gen 50
```

**预期输出**：
- EPANET优化：~5000秒（~83分钟）
- NECF优化：~50秒（~1分钟）
- 加速比：~100x
- 解质量差距：< 5%

### 4. 查看结果

```bash
cd ../results
ls exp_a_screening/
ls exp_b_optimization/
```

---

## 📊 项目结构说明

```
project/
├── src/                          # 核心代码
│   ├── surrogate/                # NECF代理模型
│   │   └── necf_wrapper.py       # 模型封装（当前为模拟模式）
│   ├── optimization/             # 优化框架
│   │   ├── objectives.py         # 目标函数（成本、压力）
│   │   ├── constraints.py        # 约束条件
│   │   ├── problem.py            # 优化问题定义
│   │   └── optimizer.py          # 优化器（GA/NSGA-II）
│   └── evaluation/               # 评估模块
│       └── epanet_checker.py     # EPANET复核
├── experiments/                  # 实验脚本
│   ├── exp_a_screening.py        # 实验A：方案筛选
│   └── exp_b_optimization.py     # 实验B：优化闭环
├── utils/                        # 工具函数
│   └── solution_generator.py     # 方案生成器
└── results/                      # 实验结果
```

---

## 🎯 核心概念

### 1. 优化问题

**决策变量**：每个管段的新管径（从标准管径库选择）

**目标函数**：
```
minimize J = α·成本 + β·压力惩罚

成本 = Σ (管段长度 × 单位成本)
压力惩罚 = Σ max(0, P_min - P_i)²
```

**约束条件**：
- 预算约束：总成本 ≤ 预算上限
- 压力约束：所有节点压力 ≥ 最小压力
- 工程约束：只能扩径，不能缩径

### 2. 两种优化方法

**方法1：EPANET内核（Baseline）**
```
优化器 → EPANET仿真(~2秒) → 目标函数 → 更新方案
```
- 优点：精度高
- 缺点：速度慢

**方法2：NECF内核（提出方法）**
```
优化器 → NECF预测(~20ms) → 目标函数 → 更新方案
         ↓
    Top-k方案 → EPANET复核
```
- 优点：速度快（50-100倍）
- 缺点：需要复核

---

## 🔧 自定义实验

### 修改优化参数

编辑 `experiments/exp_b_optimization.py`:

```python
# 修改种群大小和迭代代数
pop_size = 100  # 默认50
n_gen = 100     # 默认50

# 修改目标函数权重
alpha = 1.0     # 成本权重
beta = 1000.0   # 压力惩罚权重
```

### 修改约束条件

编辑 `utils/solution_generator.py`:

```python
config = {
    'budget_limit': 5000000,  # 预算上限（元）
    'min_pressure': 30.0,     # 最小压力（m）
    'max_pressure': 80.0,     # 最大压力（m）
}
```

### 使用真实NECF模型

编辑 `src/surrogate/necf_wrapper.py`:

```python
# 替换MockNECFSurrogate为真实模型
surrogate = NECFSurrogate(
    model_path='../../nec/checkpoints/best_model.pt',
    network_name='hanoi'
)
```

---

## 📈 结果解读

### 实验A结果

**screening_results.csv**:
```
solution_id, necf_cost, necf_pressure_penalty, epanet_cost, epanet_pressure_penalty, necf_rank, epanet_rank
0, 1234567, 0.5, 1235000, 0.48, 45, 43
1, 2345678, 1.2, 2346000, 1.18, 89, 87
...
```

**关键指标**:
- `speedup`: 加速比（期望 > 50）
- `top_10`: Top-10重合率（期望 > 70%）
- `top_20`: Top-20重合率（期望 > 65%）

### 实验B结果

**optimization_comparison.csv**:
```
method, optimization_time, best_objective, speedup
EPANET, 5000.0, 1234567, 1.0
NECF, 50.0, 1235000, 100.0
NECF_verified, 50.0, 1236000, 100.0
```

**关键指标**:
- `speedup`: 加速比（期望 > 50）
- `best_objective`: 最优目标值（NECF与EPANET差距期望 < 5%）

---

## 🐛 常见问题

### Q1: 模型加载失败
**A**: 当前使用模拟模式，不需要真实模型。如需使用真实模型，请确保模型路径正确。

### Q2: EPANET仿真失败
**A**: 检查.inp文件路径是否正确。当前使用模拟模式，不需要真实.inp文件。

### Q3: 优化时间过长
**A**: 减少种群大小或迭代代数：
```bash
python exp_b_optimization.py --pop_size 30 --n_gen 30
```

### Q4: 内存不足
**A**: 减少候选方案数量：
```bash
python exp_a_screening.py --n_solutions 100
```

---

## 📝 下一步

### 1. 完善NECF模型接口
- 实现真实模型加载
- 连接到训练好的模型
- 测试推理速度

### 2. 集成真实EPANET
- 配置.inp文件路径
- 测试仿真功能
- 验证结果准确性

### 3. 运行完整实验
- 实验A：200个方案
- 实验B：50代优化
- 实验C：鲁棒性测试

### 4. 论文撰写
- 使用实验结果
- 绘制图表
- 分析讨论

---

## 📚 相关文档

- [实验设计详细说明](EXPERIMENT_DESIGN.md)
- [优化问题建模指南](OPTIMIZATION_GUIDE.md)
- [API参考文档](API_REFERENCE.md)

---

## 💡 提示

1. **先运行小规模测试**：使用少量方案和迭代代数验证流程
2. **检查中间结果**：每个实验都会保存CSV文件，可以随时检查
3. **可视化很重要**：生成的PNG图表直观展示结果
4. **模拟模式足够测试**：当前模拟模式可以完整测试整个流程

---

## 🎓 论文相关

本项目支持论文的以下章节：

- **第4章**：基于代理模型的优化方法
  - 4.1 优化问题形式化
  - 4.2 目标函数设计
  - 4.3 约束条件
  - 4.4 优化算法
  - 4.5 EPANET复核机制

- **第5章**：实验与分析
  - 5.3 候选方案筛选实验（实验A）
  - 5.4 优化闭环实验（实验B）⭐ 核心
  - 5.5 鲁棒性测试（实验C）

---

## 📧 支持

如有问题，请查看：
1. 代码注释
2. 文档说明
3. 实验输出日志
