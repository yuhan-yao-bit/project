# 🚀 完整实验运行指南

**更新时间**: 2026-05-03  
**状态**: ✅ 所有实验脚本已完成

---

## 📋 实验概览

| 实验 | 脚本 | 状态 | 预计时间 |
|------|------|------|---------|
| 实验A | exp_a_screening.py | ✅ 已创建 | ~2分钟 |
| 实验B | exp_b_optimization.py | ✅ 已创建 | ~5-10分钟 |
| 实验C | exp_c_robustness.py | ✅ 已创建 | ~8-15分钟 |

---

## ⚠️ 运行前准备

### 第1步：修复环境（必需！）

在PowerShell中运行：

```powershell
# 激活你的conda环境
conda activate physics_informed_GNN_water

# 进入项目目录
cd D:\ppo\project

# 运行环境修复脚本
python fix_exp_b.py
```

按提示输入 `y` 确认修复。

### 第2步：验证环境

```powershell
python quick_start.py
```

如果看到 `[成功] 所有测试通过！`，说明环境正常。

---

## 🎯 运行实验的命令

### 方法1：分别运行每个实验（推荐）

#### 实验A：候选方案快速筛选

**小规模测试（快速验证）**
```powershell
python main.py --exp a --network hanoi --n_solutions 10
```
预计时间：~30秒

**完整规模（论文用）**
```powershell
python main.py --exp a --network hanoi --n_solutions 200
```
预计时间：~2分钟

---

#### 实验B：优化闭环（核心实验）

**小规模测试（快速验证）**
```powershell
python main.py --exp b --network hanoi --pop_size 20 --n_gen 10
```
预计时间：~1分钟

**完整规模（论文用）**
```powershell
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50
```
预计时间：~5-10分钟

---

#### 实验C：鲁棒性测试

**小规模测试（快速验证）**
```powershell
python main.py --exp c --network hanoi --pop_size 20 --n_gen 20
```
预计时间：~5分钟

**完整规模（论文用）**
```powershell
python main.py --exp c --network hanoi --pop_size 30 --n_gen 30
```
预计时间：~8-15分钟

---

### 方法2：一次运行所有实验

```powershell
python main.py --exp all --network hanoi --n_solutions 200 --pop_size 50 --n_gen 50
```

预计总时间：~20-30分钟

---

## 📊 查看结果

### 实验A结果
```powershell
cd results/exp_a_screening
dir
```

文件：
- `screening_results.csv` - 所有方案的评估结果
- `statistics.csv` - 统计指标（加速比、重合率等）
- `screening_results.png` - 可视化图表

### 实验B结果
```powershell
cd results/exp_b_optimization
dir
```

文件：
- `optimization_comparison.csv` - NECF vs EPANET对比
- `convergence_history.csv` - 收敛历史
- `optimization_comparison.png` - 对比图表
- `solution_quality.png` - 解质量图表

### 实验C结果
```powershell
cd results/exp_c_robustness
dir
```

文件：
- `robustness_results.csv` - 所有场景的测试结果
- `robustness_statistics.csv` - 统计指标
- `robustness_comparison.png` - 鲁棒性对比图表

---

## 🎓 推荐的运行顺序（论文用）

### 阶段1：快速验证（确保一切正常）

```powershell
# 1. 修复环境
python fix_exp_b.py

# 2. 快速测试
python quick_start.py

# 3. 小规模实验A
python main.py --exp a --network hanoi --n_solutions 10

# 4. 小规模实验B
python main.py --exp b --network hanoi --pop_size 20 --n_gen 10

# 5. 小规模实验C
python main.py --exp c --network hanoi --pop_size 20 --n_gen 20
```

总时间：~10分钟

---

### 阶段2：完整实验（论文数据）

```powershell
# 1. 完整实验A（200个方案）
python main.py --exp a --network hanoi --n_solutions 200

# 2. 完整实验B（50×50代）
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50

# 3. 完整实验C（30×30代，8个场景）
python main.py --exp c --network hanoi --pop_size 30 --n_gen 30
```

总时间：~20-30分钟

---

## 💡 高级用法

### 后台运行（推荐用于长时间实验）

```powershell
# 实验A
python main.py --exp a --network hanoi --n_solutions 200 > exp_a.log 2>&1

# 实验B
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50 > exp_b.log 2>&1

# 实验C
python main.py --exp c --network hanoi --pop_size 30 --n_gen 30 > exp_c.log 2>&1
```

查看日志：
```powershell
type exp_a.log
type exp_b.log
type exp_c.log
```

### 直接运行实验脚本

```powershell
cd experiments

# 实验A
python exp_a_screening.py --network hanoi --n_solutions 200

# 实验B
python exp_b_optimization.py --network hanoi --pop_size 50 --n_gen 50

# 实验C
python exp_c_robustness.py --network hanoi --pop_size 30 --n_gen 30
```

---

## ❓ 常见问题

### Q1: 实验B失败，提示numpy/pandas错误
**A**: 运行 `python fix_exp_b.py` 修复环境

### Q2: 实验运行很慢
**A**: 
- 小规模测试：减少 `--n_solutions`、`--pop_size`、`--n_gen`
- 使用后台运行：添加 `> exp.log 2>&1`

### Q3: 如何只重新运行某个实验？
**A**: 直接运行对应的命令，结果会覆盖之前的

### Q4: 结果文件在哪里？
**A**: 所有结果在 `results/` 目录下，按实验分类

### Q5: 如何验证实验是否成功？
**A**: 检查 `results/` 目录下是否有对应的CSV和PNG文件

---

## 📈 实验参数说明

### 实验A参数
- `--network`: 管网名称（默认: hanoi）
- `--n_solutions`: 候选方案数量（推荐: 200）

### 实验B参数
- `--network`: 管网名称（默认: hanoi）
- `--pop_size`: 种群大小（推荐: 50）
- `--n_gen`: 迭代代数（推荐: 50）

### 实验C参数
- `--network`: 管网名称（默认: hanoi）
- `--pop_size`: 种群大小（推荐: 30）
- `--n_gen`: 迭代代数（推荐: 30）

---

## 🎯 论文所需的实验配置

根据 `EXPERIMENT_DESIGN.md`，论文需要：

| 实验 | 配置 | 命令 |
|------|------|------|
| 实验A | 200个方案 | `python main.py --exp a --n_solutions 200` |
| 实验B | 50×50代 | `python main.py --exp b --pop_size 50 --n_gen 50` |
| 实验C | 30×30代 | `python main.py --exp c --pop_size 30 --n_gen 30` |

---

## 📞 需要帮助？

如果遇到问题：
1. 查看 `FIX_EXPERIMENT_B.md` - 环境问题解决方案
2. 查看 `TROUBLESHOOTING.md` - 故障排除指南
3. 查看 `PROJECT_STATUS.md` - 项目状态报告
4. 运行 `python check_and_fix_env.py` - 环境诊断工具

---

## ✅ 完成检查清单

运行完所有实验后，检查以下文件是否存在：

```
results/
├── exp_a_screening/
│   ├── screening_results.csv ✓
│   ├── statistics.csv ✓
│   └── screening_results.png ✓
├── exp_b_optimization/
│   ├── optimization_comparison.csv ✓
│   ├── convergence_history.csv ✓
│   ├── optimization_comparison.png ✓
│   └── solution_quality.png ✓
└── exp_c_robustness/
    ├── robustness_results.csv ✓
    ├── robustness_statistics.csv ✓
    └── robustness_comparison.png ✓
```

如果所有文件都存在，恭喜！所有实验已完成！🎉
