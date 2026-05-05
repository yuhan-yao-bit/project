# 环境问题修复指南

## 问题描述

实验B运行时出现错误：
```
ValueError: numpy.dtype size changed, may indicate binary incompatibility. Expected 96 from C header, got 88 from PyObject
```

这是因为pandas是用旧版本的numpy编译的，但当前环境中numpy版本更新了，导致二进制不兼容。

## 解决方案

### 方法1：使用修复脚本（推荐）

在PowerShell中运行：
```powershell
cd D:\ppo\project
conda activate physics_informed_GNN_water
.\fix_environment.bat
```

或在bash中运行：
```bash
cd /d/ppo/project
conda activate physics_informed_GNN_water
bash fix_environment.sh
```

### 方法2：手动修复

在你的conda环境中执行以下命令：

```powershell
# 激活环境
conda activate physics_informed_GNN_water

# 卸载numpy和pandas
pip uninstall -y numpy pandas

# 安装兼容版本
pip install numpy==1.24.3
pip install pandas==2.0.3

# 安装其他依赖
pip install pymoo scipy matplotlib seaborn tqdm
```

### 方法3：使用conda安装（最稳定）

```powershell
conda activate physics_informed_GNN_water
conda install numpy pandas scipy matplotlib seaborn
pip install pymoo tqdm
```

## 验证修复

修复后，运行以下命令验证：

```powershell
python -c "import numpy; import pandas; import pymoo; print('环境正常！')"
```

如果没有报错，说明环境已修复。

## 重新运行实验

### 小规模测试（快速验证）
```bash
cd D:\ppo\project
python quick_start.py
```

### 完整实验B
```bash
cd D:\ppo\project
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50 > exp_b_full.log 2>&1
```

预计运行时间：约5-10分钟

## 常见问题

**Q: 为什么会出现这个问题？**
A: pandas包含用C/Cython编译的二进制扩展，这些扩展在编译时链接到特定版本的numpy。当numpy升级后，二进制接口可能不兼容。

**Q: 为什么要降级numpy？**
A: 使用numpy 1.24.3和pandas 2.0.3是经过测试的稳定组合，可以避免兼容性问题。

**Q: 会影响其他项目吗？**
A: 不会，因为你使用的是conda虚拟环境，修改只影响当前环境。
