# 🚀 快速运行命令清单

## 第1步：修复环境（必需！）
```powershell
conda activate physics_informed_GNN_water
cd D:\ppo\project
python fix_exp_b.py
```

## 第2步：验证环境
```powershell
python quick_start.py
```

## 第3步：运行完整实验（论文用）

### 实验A（2分钟）
```powershell
python main.py --exp a --network hanoi --n_solutions 200
```

### 实验B（5-10分钟）
```powershell
python main.py --exp b --network hanoi --pop_size 50 --n_gen 50
```

### 实验C（8-15分钟）
```powershell
python main.py --exp c --network hanoi --pop_size 30 --n_gen 30
```

## 或者：一次运行所有实验（20-30分钟）
```powershell
python main.py --exp all --network hanoi --n_solutions 200 --pop_size 50 --n_gen 50
```

## 查看结果
```powershell
cd results
dir
```

---

详细说明请查看：RUN_EXPERIMENTS.md
