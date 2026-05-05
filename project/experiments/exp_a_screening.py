"""
实验A：候选方案快速筛选实验

目标：验证NECF作为方案筛选器的有效性

实验内容：
1. 生成200个随机改造方案
2. 使用NECF快速评估所有方案
3. 使用EPANET评估所有方案（作为真值）
4. 对比NECF和EPANET的排序一致性
5. 计算Top-k重合率和加速比
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import pandas as pd
import time
from tqdm import tqdm
import matplotlib.pyplot as plt

from src.surrogate.model_loader import create_necf_surrogate
from src.evaluation.epanet_checker import EPANETChecker, SolutionRanker
from utils.solution_generator import SolutionGenerator, create_hanoi_baseline_config


def run_experiment_a(
    network_name: str = 'hanoi',
    n_solutions: int = 200,
    output_dir: str = '../results/exp_a_screening'
):
    """
    运行实验A

    Args:
        network_name: 管网名称
        n_solutions: 候选方案数量
        output_dir: 输出目录
    """
    print("="*80)
    print("实验A：候选方案快速筛选实验")
    print("="*80)

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 1. 初始化
    print("\n[1/6] 初始化模型和配置...")
    config = create_hanoi_baseline_config()

    # 初始化NECF代理模型（自动查找检查点）
    surrogate = create_necf_surrogate(
        network_name=network_name,
        auto_find_checkpoint=True,
        use_simulation=False  # 尝试使用真实模型
    )

    # 初始化EPANET复核器（模拟模式）
    inp_file = f'../../nec/data/raw/{network_name}/network/{network_name}.inp'
    epanet_checker = EPANETChecker(inp_file)

    # 2. 生成候选方案
    print(f"\n[2/6] 生成 {n_solutions} 个候选方案...")
    generator = SolutionGenerator(
        n_pipes=config['n_pipes'],
        original_diameters=config['original_diameters'],
        seed=42
    )

    solutions = generator.generate_diverse_solutions(n_solutions)
    print(f"[OK] 已生成 {len(solutions)} 个方案")

    # 3. NECF快速评估
    print(f"\n[3/6] 使用NECF评估所有方案...")
    necf_start = time.time()

    necf_results = []
    for i, solution in enumerate(tqdm(solutions, desc="NECF评估")):
        hydraulic_state = surrogate.predict(solution)

        # 计算目标函数
        from src.optimization.objectives import ObjectiveFunctions
        obj_func = ObjectiveFunctions(config)
        cost, pressure_penalty = obj_func.compute_multi_objectives(solution, hydraulic_state)

        necf_results.append({
            'solution_id': i,
            'cost': cost,
            'pressure_penalty': pressure_penalty,
            'hydraulic_state': hydraulic_state,
        })

    necf_end = time.time()
    necf_time = necf_end - necf_start

    print(f"[OK] NECF评估完成，耗时: {necf_time:.2f}秒")

    # 4. EPANET评估
    print(f"\n[4/6] 使用EPANET评估所有方案...")
    epanet_start = time.time()

    epanet_results = []
    for i, solution in enumerate(tqdm(solutions, desc="EPANET评估")):
        hydraulic_state = epanet_checker.simulate(solution)

        # 计算目标函数
        obj_func = ObjectiveFunctions(config)
        cost, pressure_penalty = obj_func.compute_multi_objectives(solution, hydraulic_state)

        epanet_results.append({
            'solution_id': i,
            'cost': cost,
            'pressure_penalty': pressure_penalty,
            'hydraulic_state': hydraulic_state,
        })

    epanet_end = time.time()
    epanet_time = epanet_end - epanet_start

    print(f"[OK] EPANET评估完成，耗时: {epanet_time:.2f}秒")

    # 5. 对比排序
    print(f"\n[5/6] 对比NECF和EPANET的排序...")

    # 按成本排序
    necf_ranking = SolutionRanker.rank_by_cost(necf_results)
    epanet_ranking = SolutionRanker.rank_by_cost(epanet_results)

    # 计算Top-k重合率
    top_k_values = [5, 10, 20, 50]
    overlap_rates = {}

    for k in top_k_values:
        overlap = SolutionRanker.compute_ranking_overlap(necf_ranking, epanet_ranking, top_k=k)
        overlap_rates[f'top_{k}'] = overlap
        print(f"  Top-{k} 重合率: {overlap*100:.1f}%")

    # 6. 保存结果
    print(f"\n[6/6] 保存结果...")

    # 保存数据
    results_df = pd.DataFrame({
        'solution_id': range(n_solutions),
        'necf_cost': [r['cost'] for r in necf_results],
        'necf_pressure_penalty': [r['pressure_penalty'] for r in necf_results],
        'epanet_cost': [r['cost'] for r in epanet_results],
        'epanet_pressure_penalty': [r['pressure_penalty'] for r in epanet_results],
        'necf_rank': [necf_ranking.index(i) for i in range(n_solutions)],
        'epanet_rank': [epanet_ranking.index(i) for i in range(n_solutions)],
    })

    results_df.to_csv(f'{output_dir}/screening_results.csv', index=False)

    # 保存统计信息
    stats = {
        'n_solutions': n_solutions,
        'necf_time': necf_time,
        'epanet_time': epanet_time,
        'speedup': epanet_time / necf_time,
        'necf_time_per_solution': necf_time / n_solutions,
        'epanet_time_per_solution': epanet_time / n_solutions,
        **overlap_rates,
    }

    stats_df = pd.DataFrame([stats])
    stats_df.to_csv(f'{output_dir}/statistics.csv', index=False)

    # 7. 可视化
    print(f"\n[7/7] 生成可视化...")
    plot_screening_results(results_df, stats, output_dir)

    # 打印总结
    print("\n" + "="*80)
    print("实验A完成！")
    print("="*80)
    print(f"\n关键结果：")
    print(f"  - NECF评估时间: {necf_time:.2f}秒 ({necf_time/n_solutions*1000:.1f}ms/方案)")
    print(f"  - EPANET评估时间: {epanet_time:.2f}秒 ({epanet_time/n_solutions*1000:.1f}ms/方案)")
    print(f"  - 加速比: {stats['speedup']:.1f}x")
    print(f"  - Top-10重合率: {overlap_rates['top_10']*100:.1f}%")
    print(f"  - Top-20重合率: {overlap_rates['top_20']*100:.1f}%")
    print(f"\n结果已保存到: {output_dir}")


def plot_screening_results(results_df, stats, output_dir):
    """绘制筛选结果"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # 1. 成本对比散点图
    ax = axes[0, 0]
    ax.scatter(results_df['epanet_cost'], results_df['necf_cost'], alpha=0.5)
    ax.plot([results_df['epanet_cost'].min(), results_df['epanet_cost'].max()],
            [results_df['epanet_cost'].min(), results_df['epanet_cost'].max()],
            'r--', label='y=x')
    ax.set_xlabel('EPANET Cost')
    ax.set_ylabel('NECF Cost')
    ax.set_title('Cost Comparison')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 2. 排序对比
    ax = axes[0, 1]
    top_20_epanet = results_df.nsmallest(20, 'epanet_cost')
    ax.scatter(top_20_epanet['epanet_rank'], top_20_epanet['necf_rank'], s=100, alpha=0.6)
    ax.plot([0, 20], [0, 20], 'r--', label='Perfect Match')
    ax.set_xlabel('EPANET Rank')
    ax.set_ylabel('NECF Rank')
    ax.set_title('Top-20 Ranking Comparison')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 3. 时间对比
    ax = axes[1, 0]
    methods = ['NECF', 'EPANET']
    times = [stats['necf_time'], stats['epanet_time']]
    colors = ['#2ecc71', '#e74c3c']
    bars = ax.bar(methods, times, color=colors, alpha=0.7)
    ax.set_ylabel('Time (seconds)')
    ax.set_title(f'Evaluation Time (Speedup: {stats["speedup"]:.1f}x)')
    ax.grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for bar, time_val in zip(bars, times):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{time_val:.2f}s',
                ha='center', va='bottom')

    # 4. Top-k重合率
    ax = axes[1, 1]
    k_values = [5, 10, 20, 50]
    overlap_rates = [stats[f'top_{k}'] * 100 for k in k_values]
    ax.plot(k_values, overlap_rates, 'o-', linewidth=2, markersize=8, color='#3498db')
    ax.set_xlabel('Top-k')
    ax.set_ylabel('Overlap Rate (%)')
    ax.set_title('Top-k Overlap Rate')
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 105])

    # 添加数值标签
    for k, rate in zip(k_values, overlap_rates):
        ax.text(k, rate + 2, f'{rate:.1f}%', ha='center')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/screening_results.png', dpi=300, bbox_inches='tight')
    print(f"[OK] 图表已保存: {output_dir}/screening_results.png")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='实验A：候选方案快速筛选')
    parser.add_argument('--network', type=str, default='hanoi', help='管网名称')
    parser.add_argument('--n_solutions', type=int, default=200, help='候选方案数量')
    parser.add_argument('--output_dir', type=str, default='../results/exp_a_screening', help='输出目录')

    args = parser.parse_args()

    run_experiment_a(
        network_name=args.network,
        n_solutions=args.n_solutions,
        output_dir=args.output_dir
    )
