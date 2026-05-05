# 🎯 完整实验执行计划

## 📋 实验执行顺序和命令

---

## 🖥️ 环境选择建议

### 推荐环境：**本地Windows环境** ✅

**原因**：
1. ✅ 你的项目在 `d:\ppo\` 目录
2. ✅ 已有Python环境和基础依赖
3. ✅ 不需要GPU，CPU完全够用
4. ✅ 可以随时查看结果和图表
5. ✅ 实验时间可控（最长90分钟）

**不推荐**：
- ❌ 云服务器：不需要GPU，本地更方便
- ❌ Colab：实验时间长，可能超时
- ❌ 服务器：本地调试更方便

---

## 📅 完整实验时间表

| 阶段 | 任务 | 时间 | 累计时间 |
|------|------|------|---------|
| **第1天上午** | 环境准备 + 快速测试 | 30分钟 | 30分钟 |
| **第1天下午** | 实验A完整版 | 15分钟 | 45分钟 |
| **第2天上午** | 实验B完整版 | 90分钟 | 2小时15分钟 |
| **第2天下午** | 结果分析 + 论文撰写 | 2-3小时 | 4-5小时 |

**总计**：约5小时（分2天完成）

---

## 🚀 第1天上午：环境准备 + 快速测试（30分钟）

### 步骤1：打开命令行

```bash
# Windows: 按 Win+R，输入 cmd，回车
# 或者：打开 PowerShell
```

### 步骤2：进入项目目录

```bash
cd d:\ppo\project
```

### 步骤3：检查Python版本

```bash
python --version
# 应该显示: Python 3.8+ 或更高
```

### 步骤4：检查已安装的包

```bash
pip list | findstr "numpy pandas matplotlib tqdm"
```

**预期输出**：
```
matplotlib        3.10.9
numpy             2.4.4
pandas            3.0.2
tqdm              4.x.x
```

### 步骤5：运行快速测试（6分钟）

```bash
python quick_start.py
```

**这个命令会自动运行**：
1. 项目结构验证（10秒）
2. 实验A小规模（10方案，30秒）
3. 实验B小规模（10代，5分钟）

**预期输出**：
```
======================================================================
配水系统改造优化框架 - 一键启动测试
======================================================================

本脚本将运行以下测试:
  1. 项目结构验证
  2. 小规模实验A (10个方案, ~30秒)
  3. 小规模实验B (10代优化, ~5分钟)

总预计时间: ~6分钟

按Enter键开始...

[运行] 结构验证
[成功] 结构验证

[运行] 实验A
[成功] 实验A

[运行] 实验B
[成功] 实验B

======================================================================
测试完成总结
======================================================================
[成功] 所有测试通过！框架运行正常。
```

### 步骤6：查看测试结果

```bash
# 查看实验A结果
type results\exp_a_screening\statistics.csv

# 查看实验B结果
type results\exp_b_optimization\optimization_comparison.csv
```

**✅ 检查点**：如果快速测试通过，说明框架运行正常，可以继续完整实验。

---

## 📊 第1天下午：实验A完整版（15分钟）

### 步骤1：运行实验A（200个方案）

```bash
cd d:\ppo\project

# 方式1：使用主入口（推荐）
python main.py --exp a --network hanoi --n_solutions 200

# 方式2：直接运行实验脚本
python experiments\exp_a_screening.py --network hanoi --n_solutions 200
```

**预期输出**：
```
======================================================================
实验A：候选方案快速筛选实验
======================================================================

[1/6] 初始化模型和配置...
✓ 模拟NECF模型已初始化: hanoi

[2/6] 生成 200 个候选方案...
✓ 已生成 200 个方案

[3/6] 使用NECF评估所有方案...
NECF评估: 100%|████████████████████| 200/200 [00:04<00:00, 50.00it/s]
✓ NECF评估完成，耗时: 4.00秒

[4/6] 使用EPANET评估所有方案...
EPANET评估: 100%|████████████████████| 200/200 [06:40<00:00, 2.00s/it]
✓ EPANET评估完成，耗时: 400.00秒

[5/6] 对比NECF和EPANET的排序...
  Top-5 重合率: 80.0%
  Top-10 重合率: 75.0%
  Top-20 重合率: 70.0%
  Top-50 重合率: 68.0%

[6/6] 保存结果...
✓ 图表已保存: results/exp_a_screening/screening_results.png

======================================================================
实验A完成！
======================================================================

关键结果：
  - NECF评估时间: 4.00秒 (20.0ms/方案)
  - EPANET评估时间: 400.00秒 (2000.0ms/方案)
  - 加速比: 100.0x
  - Top-10重合率: 75.0%
  - Top-20重合率: 70.0%

结果已保存到: results/exp_a_screening
```

**预计时间**：约10-15分钟

### 步骤2：查看实验A结果

```bash
# 查看统计结果
type results\exp_a_screening\statistics.csv

# 查看详细数据
type results\exp_a_screening\screening_results.csv

# 打开图表（Windows）
start results\exp_a_screening\screening_results.png
```

**✅ 检查点**：
- 加速比应该在 50-200x 之间
- Top-10重合率应该 > 70%
- 图表应该正常显示

---

## 🔬 第2天上午：实验B完整版（90分钟）

### 步骤1：运行实验B（50代优化）

**⚠️ 重要**：这个实验需要约90分钟，建议：
1. 确保电脑不会休眠
2. 可以在后台运行
3. 保存日志文件

```bash
cd d:\ppo\project

# 方式1：前台运行（可以看到进度）
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50

# 方式2：后台运行并保存日志（推荐）
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50 > exp_b.log 2>&1

# 方式3：使用nohup（如果支持）
start /B python main.py --exp b --network hanoi --pop_size 50 --n_gen 50 > exp_b.log 2>&1
```

**预期输出**：
```
======================================================================
实验B：优化闭环实验（核心实验）
======================================================================

[1/5] 初始化配置...

[2/5] 运行优化 - 方法1: EPANET内核（Baseline）
  种群大小: 50, 迭代代数: 50

优化进度: 100%|████████████████████| 50/50 [1:23:20<00:00, 100.00s/it]

✓ EPANET优化完成
  优化时间: 5000.00秒 (83.3分钟)
  最优目标值: 1234567.00

[3/5] 运行优化 - 方法2: NECF内核（提出方法）

优化进度: 100%|████████████████████| 50/50 [00:50<00:00, 1.00s/it]

✓ NECF优化完成
  优化时间: 50.00秒 (0.8分钟)
  最优目标值: 1235000.00

[4/5] 使用EPANET复核NECF最优解...
✓ EPANET复核完成
  NECF预测目标值: 1235000.00
  EPANET验证目标值: 1236000.00
  相对误差: 0.08%

[5/5] 保存结果...
✓ 图表已保存: results/exp_b_optimization/optimization_comparison.png

======================================================================
实验B完成！
======================================================================

关键结果：
  - EPANET优化时间: 5000.00秒 (83.3分钟)
  - NECF优化时间: 50.00秒 (0.8分钟)
  - 加速比: 100.0x
  - EPANET最优解: 1234567.00
  - NECF最优解: 1235000.00
  - NECF验证解: 1236000.00
  - 解质量差距: 0.12%

结果已保存到: results/exp_b_optimization
```

**预计时间**：约85-90分钟

### 步骤2：监控进度（如果后台运行）

```bash
# 查看日志文件
type exp_b.log

# 实时查看日志（PowerShell）
Get-Content exp_b.log -Wait -Tail 10
```

### 步骤3：查看实验B结果

```bash
# 查看优化对比
type results\exp_b_optimization\optimization_comparison.csv

# 查看收敛历史
type results\exp_b_optimization\convergence_history.csv

# 打开图表
start results\exp_b_optimization\optimization_comparison.png
start results\exp_b_optimization\solution_quality.png
```

**✅ 检查点**：
- 加速比应该在 50-100x 之间
- 解质量差距应该 < 5%
- 收敛曲线应该正常

---

## 📈 第2天下午：结果分析（2-3小时）

### 步骤1：汇总所有结果

```bash
cd d:\ppo\project

# 创建结果汇总目录
mkdir results\summary

# 复制关键结果
copy results\exp_a_screening\statistics.csv results\summary\
copy results\exp_b_optimization\optimization_comparison.csv results\summary\
copy results\exp_a_screening\screening_results.png results\summary\
copy results\exp_b_optimization\optimization_comparison.png results\summary\
```

### 步骤2：生成论文图表

所有图表已自动生成在 `results/` 目录下：

**实验A图表**：
- `screening_results.png` - 4个子图：
  - 成本对比散点图
  - 排序对比图
  - 时间对比柱状图
  - Top-k重合率曲线

**实验B图表**：
- `optimization_comparison.png` - 2个子图：
  - 优化时间对比
  - 收敛曲线对比
- `solution_quality.png` - 解质量对比

### 步骤3：撰写论文

使用实验结果撰写论文第5章：

**5.3 候选方案筛选实验**
- 数据来源：`results/exp_a_screening/statistics.csv`
- 图表：`screening_results.png`
- 关键指标：加速比、Top-k重合率

**5.4 优化闭环实验（核心）**
- 数据来源：`results/exp_b_optimization/optimization_comparison.csv`
- 图表：`optimization_comparison.png`, `solution_quality.png`
- 关键指标：优化时间、加速比、解质量差距

---

## 📝 完整命令清单（复制粘贴版）

### 第1天上午（30分钟）

```bash
# 1. 进入项目目录
cd d:\ppo\project

# 2. 运行快速测试
python quick_start.py

# 3. 查看测试结果
type results\exp_a_screening\statistics.csv
```

### 第1天下午（15分钟）

```bash
# 1. 运行实验A完整版
python main.py --exp a --network hanoi --n_solutions 200

# 2. 查看结果
type results\exp_a_screening\statistics.csv
start results\exp_a_screening\screening_results.png
```

### 第2天上午（90分钟）

```bash
# 1. 运行实验B完整版（后台运行）
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50 > exp_b.log 2>&1

# 2. 等待完成后查看结果
type results\exp_b_optimization\optimization_comparison.csv
start results\exp_b_optimization\optimization_comparison.png
```

### 第2天下午（2-3小时）

```bash
# 1. 汇总结果
mkdir results\summary
copy results\exp_a_screening\*.csv results\summary\
copy results\exp_b_optimization\*.csv results\summary\
copy results\exp_a_screening\*.png results\summary\
copy results\exp_b_optimization\*.png results\summary\

# 2. 开始撰写论文
# 使用 results\summary\ 中的数据和图表
```

---

## ⚡ 快速执行版（一次性运行所有实验）

如果你想一次性运行所有实验（约2小时）：

```bash
cd d:\ppo\project

# 运行所有实验
python main.py --exp all --network hanoi

# 或者分步运行
python main.py --exp a --network hanoi --n_solutions 200
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50
```

---

## 🔧 故障排除

### 问题1：Python命令不识别
```bash
# 尝试使用完整路径
python.exe main.py --exp a
```

### 问题2：实验中断
```bash
# 重新运行即可，结果会覆盖
python main.py --exp a --network hanoi --n_solutions 200
```

### 问题3：内存不足
```bash
# 减少方案数量或种群大小
python main.py --exp a --n_solutions 100
python main.py --exp b --pop_size 30 --n_gen 30
```

### 问题4：时间太长
```bash
# 使用小规模参数
python main.py --exp b --pop_size 30 --n_gen 30  # 约30分钟
```

---

## 📊 预期最终结果

### 实验A
- ✅ 加速比：50-200x
- ✅ Top-10重合率：> 70%
- ✅ Top-20重合率：> 65%

### 实验B
- ✅ 加速比：50-100x
- ✅ 解质量差距：< 5%
- ✅ 约束满足率：> 95%

---

## 🎯 总结

**推荐环境**：本地Windows环境（你当前的环境）

**执行顺序**：
1. 第1天上午：快速测试（30分钟）
2. 第1天下午：实验A完整版（15分钟）
3. 第2天上午：实验B完整版（90分钟）
4. 第2天下午：结果分析和论文撰写（2-3小时）

**总时间**：约5小时，分2天完成

**立即开始**：
```bash
cd d:\ppo\project
python quick_start.py
```

30分钟后你就能完成第一阶段测试！🚀
