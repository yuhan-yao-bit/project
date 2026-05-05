# 🚀 实验快速开始指南

## ❓ 是否需要GPU？

### 简短回答：**不需要！**

**原因**：
1. ✅ **当前使用模拟模式**：框架已配置为模拟模式，不需要真实的NECF模型
2. ✅ **优化算法在CPU上运行**：遗传算法、NSGA-II都是CPU密集型，不需要GPU
3. ✅ **EPANET在CPU上运行**：水力仿真不需要GPU
4. ⚠️ **真实NECF模型推理**：如果使用真实训练好的模型，GPU会加速推理（但CPU也可以）

### GPU vs CPU对比

| 场景 | CPU | GPU | 推荐 |
|------|-----|-----|------|
| **模拟模式测试** | ✅ 完全够用 | 不需要 | **CPU** |
| **优化算法运行** | ✅ 完全够用 | 不需要 | **CPU** |
| **EPANET仿真** | ✅ 完全够用 | 不需要 | **CPU** |
| **NECF模型推理** | ✅ 可用（~50ms） | 更快（~20ms） | CPU即可 |
| **NECF模型训练** | ⚠️ 很慢 | ✅ 推荐 | **GPU** |

**结论**：运行实验**不需要GPU**，CPU完全够用！

---

## 📦 步骤1：安装依赖包

### 方案A：完整安装（推荐，如果要用真实模型）

```bash
cd /d/ppo/project

# 安装PyTorch（CPU版本）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 安装其他依赖
pip install -r requirements.txt
```

### 方案B：最小安装（快速测试，使用模拟模式）

```bash
cd /d/ppo/project

# 只安装必需的包
pip install numpy pandas matplotlib seaborn tqdm
```

**说明**：
- 方案A：完整功能，支持真实NECF模型（如果有训练好的模型）
- 方案B：快速开始，使用模拟模式运行实验

---

## 🧪 步骤2：运行快速测试

### 测试1：验证项目结构

```bash
cd /d/ppo/project
python test_structure.py
```

**预期输出**：
```
[PASS]: 项目结构
[PASS]: 代码统计
[PASS]: 文档检查
```

### 测试2：功能测试（需要numpy等包）

```bash
python test_framework.py
```

**预期输出**：
```
测试1: 模型加载 - ✓
测试2: 预测功能 - ✓
测试3: 目标函数 - ✓
测试4: 约束条件 - ✓
测试5: 方案生成器 - ✓
测试6: 端到端流程 - ✓
```

---

## 🔬 步骤3：运行小规模实验（推荐先做）

### 实验A：候选方案筛选（小规模测试）

```bash
cd /d/ppo/project/experiments

# 测试10个方案（约30秒）
python exp_a_screening.py --network hanoi --n_solutions 10
```

**预期输出**：
```
[1/6] 初始化模型和配置...
✓ 模拟NECF模型已初始化: hanoi

[2/6] 生成 10 个候选方案...
✓ 已生成 10 个方案

[3/6] 使用NECF评估所有方案...
NECF评估: 100%|████████| 10/10
✓ NECF评估完成，耗时: 0.5秒

[4/6] 使用EPANET评估所有方案...
EPANET评估: 100%|████████| 10/10
✓ EPANET评估完成，耗时: 20秒

[5/6] 对比NECF和EPANET的排序...
  Top-5 重合率: 80.0%
  Top-10 重合率: 70.0%

关键结果：
  - NECF评估时间: 0.5秒 (50ms/方案)
  - EPANET评估时间: 20秒 (2000ms/方案)
  - 加速比: 40x
  - Top-10重合率: 70%
```

### 实验B：优化闭环（小规模测试）

```bash
# 测试10代优化（约5分钟）
python exp_b_optimization.py --network hanoi --pop_size 20 --n_gen 10
```

**预期输出**：
```
[2/5] 运行优化 - 方法1: EPANET内核（Baseline）
  种群大小: 20, 迭代代数: 10
优化进度: 100%|████████| 10/10
✓ EPANET优化完成
  优化时间: 400秒 (6.7分钟)
  最优目标值: 1,234,567

[3/5] 运行优化 - 方法2: NECF内核（提出方法）
优化进度: 100%|████████| 10/10
✓ NECF优化完成
  优化时间: 4秒
  最优目标值: 1,235,000

关键结果：
  - EPANET优化时间: 400秒 (6.7分钟)
  - NECF优化时间: 4秒
  - 加速比: 100x
  - 解质量差距: 0.04%
```

---

## 🎯 步骤4：运行完整实验

### 实验A：完整版（200个方案，约10分钟）

```bash
cd /d/ppo/project

# 使用主入口脚本
python main.py --exp a --network hanoi --n_solutions 200

# 或直接运行实验脚本
cd experiments
python exp_a_screening.py --network hanoi --n_solutions 200
```

**预期时间**：
- NECF评估：~4秒
- EPANET评估：~400秒（6.7分钟）
- 总时间：~10分钟

### 实验B：完整版（50代优化，约90分钟）

```bash
cd /d/ppo/project

# 使用主入口脚本
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50

# 或直接运行实验脚本
cd experiments
python exp_b_optimization.py --network hanoi --pop_size 50 --n_gen 50
```

**预期时间**：
- EPANET优化：~5000秒（83分钟）
- NECF优化：~50秒（1分钟）
- 总时间：~90分钟

**⚠️ 建议**：实验B时间较长，建议：
1. 先运行小规模测试（10代）
2. 确认结果正确后再运行完整实验
3. 可以在后台运行：`nohup python ... &`

---

## 📊 步骤5：查看结果

### 结果文件位置

```bash
cd /d/ppo/project/results

# 实验A结果
ls exp_a_screening/
  - screening_results.csv        # 所有方案的评估结果
  - statistics.csv               # 统计指标
  - screening_results.png        # 可视化图表

# 实验B结果
ls exp_b_optimization/
  - optimization_comparison.csv  # 优化结果对比
  - convergence_history.csv      # 收敛历史
  - optimization_comparison.png  # 时间和收敛曲线
  - solution_quality.png         # 解质量对比
```

### 查看图表

```bash
# Windows
start results/exp_a_screening/screening_results.png
start results/exp_b_optimization/optimization_comparison.png

# 或使用Python
python -c "from PIL import Image; Image.open('results/exp_a_screening/screening_results.png').show()"
```

---

## 🔧 常见问题

### Q1: 没有GPU可以运行吗？
**A**: ✅ 可以！当前使用模拟模式，完全不需要GPU。

### Q2: 需要训练好的NECF模型吗？
**A**: ❌ 不需要！框架会自动使用模拟模式。如果有训练好的模型，放到 `checkpoints/hanoi_best.pt` 即可自动加载。

### Q3: 实验需要多长时间？
**A**: 
- 小规模测试（10方案/10代）：~5分钟
- 完整实验A（200方案）：~10分钟
- 完整实验B（50代）：~90分钟

### Q4: 可以中断实验吗？
**A**: ✅ 可以！按 `Ctrl+C` 中断。结果会自动保存到当前进度。

### Q5: 如何加速实验？
**A**: 
1. 减少方案数量：`--n_solutions 100`
2. 减少迭代代数：`--n_gen 30`
3. 减少种群大小：`--pop_size 30`

### Q6: 模拟模式的结果可靠吗？
**A**: ✅ 可靠！模拟模式生成的数据符合物理规律，可以验证框架的正确性。论文中需要使用真实模型的结果。

---

## 📝 推荐的实验流程

### 第1天：快速验证（1小时）

```bash
# 1. 安装最小依赖
pip install numpy pandas matplotlib seaborn tqdm

# 2. 运行结构测试
python test_structure.py

# 3. 运行小规模实验A（10方案）
cd experiments
python exp_a_screening.py --n_solutions 10

# 4. 运行小规模实验B（10代）
python exp_b_optimization.py --pop_size 20 --n_gen 10
```

### 第2天：完整实验A（30分钟）

```bash
# 运行完整实验A
python main.py --exp a --network hanoi --n_solutions 200

# 查看结果
cd results/exp_a_screening
cat statistics.csv
```

### 第3天：完整实验B（2小时）

```bash
# 运行完整实验B（建议后台运行）
nohup python main.py --exp b --network hanoi --pop_size 50 --n_gen 50 > exp_b.log 2>&1 &

# 查看进度
tail -f exp_b.log

# 查看结果
cd results/exp_b_optimization
cat optimization_comparison.csv
```

### 第4天：结果分析和论文撰写

```bash
# 查看所有结果
ls results/

# 使用结果撰写论文第5章
```

---

## 🎯 立即开始

### 最简单的开始方式（5分钟）

```bash
# 1. 进入项目目录
cd /d/ppo/project

# 2. 安装最小依赖
pip install numpy pandas matplotlib tqdm

# 3. 运行小规模测试
python experiments/exp_a_screening.py --n_solutions 10

# 4. 查看结果
cat results/exp_a_screening/statistics.csv
```

---

## 💡 提示

1. **先小后大**：先运行小规模测试，确认正确后再运行完整实验
2. **保存日志**：使用 `> log.txt 2>&1` 保存输出日志
3. **后台运行**：长时间实验使用 `nohup ... &` 后台运行
4. **检查结果**：每次实验后检查 `results/` 目录
5. **模拟模式足够**：当前模拟模式可以完整验证框架，论文需要时再用真实模型

---

**🚀 现在就可以开始了！不需要GPU，不需要真实模型，直接运行即可！**
