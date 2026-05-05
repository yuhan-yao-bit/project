"""
实验B：优化闭环实验（核心实验）

目标：证明NECF可以嵌入优化循环，显著加速优化过程

实验内容：
1. 使用EPANET作为内核运行优化（Baseline）
2. 使用NECF作为内核运行优化（提出方法）
3. 对NECF优化的Top-k方案用EPANET复核
4. 对比优化时间、最优解质量、Pareto前沿
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import pandas as pd
import time
import matplotlib.pyplot as plt
from tqdm import tqdm

from src.surrogate.model_loader import create_necf_surrogate
from src.evaluation.epanet_checker import EPANETChecker
from src.optimization.problem import SimplifiedWDSProblem
from src.optimization.optimizer import SimpleGeneticAlgorithm
from utils.solution_generator import create_hanoi_baseline_config


def run_experiment_b(
    network_name: str = 'hanoi',
    pop_size: int = 50,
    n_gen: int = 50,
    output_dir: str = '../results/exp_b_optimization'
):
    """
    运行实验B

    Args:
        network_name: 管网名称
        pop_size: 种群大小
        n_gen: 迭代代数
        output_dir: 输出目录
    """
    print("="*80)
    print("实验B：优化闭环实验（核心实验）")
    print("="*80)

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 1. 初始化
    print("\n[1/5] 初始化配置...")
    config = create_hanoi_baseline_config()

    # 初始化模型
    necf_surrogate = create_necf_surrogate(
        network_name=network_name,
        auto_find_checkpoint=True,
        use_simulation=False  # 尝试使用真实模型
    )
    inp_file = f'../../nec/data/raw/{network_name}/network/{network_name}.inp'
    epanet_checker = EPANETChecker(inp_file)

    # 2. 方法1：EPANET作为内核（Baseline）
    print(f"\n[2/5] 运行优化 - 方法1: EPANET内核（Baseline）")
    print(f"  种群大小: {pop_size}, 迭代代数: {n_gen}")

    epanet_problem = SimplifiedWDSProblem(
        network_config=config,
        surrogate_model=epanet_checker,  # 使用EPANET
        n_pipes=config['n_pipes']
    )

    epanet_optimizer = SimpleGeneticAlgorithm(
        problem=epanet_problem,
        pop_size=pop_size,
        n_gen=n_gen,
        seed=42
    )

    epanet_start = time.time()
    epanet_result = epanet_optimizer.optimize()
    epanet_end = time.time()
    epanet_time = epanet_end - epanet_start

    print(f"[OK] EPANET优化完成")
    print(f"  优化时间: {epanet_time:.2f}秒 ({epanet_time/60:.1f}分钟)")
    print(f"  最优目标值: {epanet_result['best_fitness']:.2f}")

    # 3. 方法2：NECF作为内核（提出方法）
    print(f"\n[3/5] 运行优化 - 方法2: NECF内核（提出方法）")

    necf_problem = SimplifiedWDSProblem(
        network_config=config,
        surrogate_model=necf_surrogate,  # 使用NECF
        n_pipes=config['n_pipes']
    )

    necf_optimizer = SimpleGeneticAlgorithm(
        problem=necf_problem,
        pop_size=pop_size,
        n_gen=n_gen,
        seed=42
    )

    necf_start = time.time()
    necf_result = necf_optimizer.optimize()
    necf_end = time.time()
    necf_time = necf_end - necf_start

    print(f"[OK] NECF优化完成")
    print(f"  优化时间: {necf_time:.2f}秒 ({necf_time/60:.1f}分钟)")
    print(f"  最优目标值: {necf_result['best_fitness']:.2f}")

    # 4. EPANET复核NECF最优解
    print(f"\n[4/5] 使用EPANET复核NECF最优解...")

    necf_best_solution = necf_problem.decode_solution(necf_result['best_solution'])
    epanet_verified_state = epanet_checker.simulate(necf_best_solution)

    # 重新计算目标值
    from src.optimization.objectives import ObjectiveFunctions
    obj_func = ObjectiveFunctions(config)
    verified_cost, verified_penalty = obj_func.compute_multi_objectives(
        necf_best_solution, epanet_verified_state
    )
    verified_objective = verified_cost + 1000.0 * verified_penalty

    print(f"[OK] EPANET复核完成")
    print(f"  NECF预测目标值: {necf_result['best_fitness']:.2f}")
    print(f"  EPANET验证目标值: {verified_objective:.2f}")
    print(f"  相对误差: {abs(verified_objective - necf_result['best_fitness']) / necf_result['best_fitness'] * 100:.2f}%")

    # 5. 保存结果
    print(f"\n[5/5] 保存结果...")

    # 统计信息
    stats = {
        'method': ['EPANET', 'NECF', 'NECF_verified'],
        'optimization_time': [epanet_time, necf_time, necf_time],
        'best_objective': [
            epanet_result['best_fitness'],
            necf_result['best_fitness'],
            verified_objective
        ],
        'speedup': [1.0, epanet_time / necf_time, epanet_time / necf_time],
    }

    stats_df = pd.DataFrame(stats)
    stats_df.to_csv(f'{output_dir}/optimization_comparison.csv', index=False)

    # 收敛历史
    history_df = pd.DataFrame({
        'generation': range(len(epanet_result['fitness_history'])),
        'epanet_best_fitness': epanet_result['fitness_history'],
        'necf_best_fitness': necf_result['fitness_history'],
    })
    history_df.to_csv(f'{output_dir}/convergence_history.csv', index=False)

    # 6. 可视化
    print(f"\n[6/6] 生成可视化...")
    plot_optimization_results(stats_df, history_df, output_dir)

    # 打印总结
    print("\n" + "="*80)
    print("实验B完成！")
    print("="*80)
    print(f"\n关键结果：")
    print(f"  - EPANET优化时间: {epanet_time:.2f}秒 ({epanet_time/60:.1f}分钟)")
    print(f"  - NECF优化时间: {necf_time:.2f}秒 ({necf_time/60:.1f}分钟)")
    print(f"  - 加速比: {epanet_time/necf_time:.1f}x")
    print(f"  - EPANET最优解: {epanet_result['best_fitness']:.2f}")
    print(f"  - NECF最优解: {necf_result['best_fitness']:.2f}")
    print(f"  - NECF验证解: {verified_objective:.2f}")
    print(f"  - 解质量差距: {abs(verified_objective - epanet_result['best_fitness']) / epanet_result['best_fitness'] * 100:.2f}%")
    print(f"\n结果已保存到: {output_dir}")


def plot_optimization_results(stats_df, history_df, output_dir):
    """绘制优化结果"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # 1. 优化时间对比
    ax = axes[0]
    methods = ['EPANET', 'NECF']
    times = [stats_df.loc[0, 'optimization_time'], stats_df.loc[1, 'optimization_time']]
    colors = ['#e74c3c', '#2ecc71']

    bars = ax.bar(methods, times, color=colors, alpha=0.7, width=0.6)
    ax.set_ylabel('Optimization Time (seconds)', fontsize=12)
    ax.set_title('Optimization Time Comparison', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for bar, time_val in zip(bars, times):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{time_val:.1f}s\n({time_val/60:.1f}min)',
                ha='center', va='bottom', fontsize=10)

    # 添加加速比标注
    speedup = times[0] / times[1]
    ax.text(0.5, max(times) * 0.8, f'Speedup: {speedup:.1f}x',
            ha='center', fontsize=14, fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))

    # 2. 收敛曲线
    ax = axes[1]
    ax.plot(history_df['generation'], history_df['epanet_best_fitness'],
            'o-', label='EPANET', linewidth=2, markersize=4, color='#e74c3c')
    ax.plot(history_df['generation'], history_df['necf_best_fitness'],
            's-', label='NECF', linewidth=2, markersize=4, color='#2ecc71')

    ax.set_xlabel('Generation', fontsize=12)
    ax.set_ylabel('Best Objective Value', fontsize=12)
    ax.set_title('Convergence Curve', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/optimization_comparison.png', dpi=300, bbox_inches='tight')
    print(f"[OK] 图表已保存: {output_dir}/optimization_comparison.png")

    # 3. 单独绘制目标值对比
    fig, ax = plt.subplots(figsize=(8, 6))

    methods = ['EPANET\nOptimized', 'NECF\nOptimized', 'NECF\nVerified']
    objectives = [
        stats_df.loc[0, 'best_objective'],
        stats_df.loc[1, 'best_objective'],
        stats_df.loc[2, 'best_objective']
    ]
    colors = ['#e74c3c', '#2ecc71', '#3498db']

    bars = ax.bar(methods, objectives, color=colors, alpha=0.7, width=0.6)
    ax.set_ylabel('Objective Value', fontsize=12)
    ax.set_title('Solution Quality Comparison', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for bar, obj_val in zip(bars, objectives):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{obj_val:.0f}',
                ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/solution_quality.png', dpi=300, bbox_inches='tight')
    print(f"[OK] 图表已保存: {output_dir}/solution_quality.png")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='实验B：优化闭环实验')
    parser.add_argument('--network', type=str, default='hanoi', help='管网名称')
    parser.add_argument('--pop_size', type=int, default=50, help='种群大小')
    parser.add_argument('--n_gen', type=int, default=50, help='迭代代数')
    parser.add_argument('--output_dir', type=str, default='../results/exp_b_optimization', help='输出目录')

    args = parser.parse_args()

    run_experiment_b(
        network_name=args.network,
        pop_size=args.pop_size,
        n_gen=args.n_gen,
        output_dir=args.output_dir
    )
