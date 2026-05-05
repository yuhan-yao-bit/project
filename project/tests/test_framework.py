"""
快速测试脚本

测试优化框架的各个组件是否正常工作
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
from src.surrogate.model_loader import create_necf_surrogate
from src.optimization.objectives import ObjectiveFunctions
from src.optimization.constraints import Constraints
from utils.solution_generator import SolutionGenerator, create_hanoi_baseline_config


def test_model_loading():
    """测试模型加载"""
    print("\n" + "="*70)
    print("测试1: 模型加载")
    print("="*70)

    # 尝试加载真实模型
    surrogate = create_necf_surrogate(
        network_name='hanoi',
        auto_find_checkpoint=True,
        use_simulation=False  # 尝试加载真实模型
    )

    # 显示模型信息
    info = surrogate.get_model_info()
    print(f"\n模型信息:")
    for key, value in info.items():
        print(f"  {key}: {value}")

    return surrogate


def test_prediction():
    """测试预测功能"""
    print("\n" + "="*70)
    print("测试2: 预测功能")
    print("="*70)

    surrogate = create_necf_surrogate('hanoi', use_simulation=True)

    # 创建测试方案
    test_solution = {
        'pipe_diameters': {i: 200 for i in range(34)},
        'original_diameters': {i: 200 for i in range(34)},
    }

    # 预测
    result = surrogate.predict(test_solution)

    print(f"\n预测结果:")
    print(f"  节点数: {len(result['node_heads'])}")
    print(f"  管段数: {len(result['pipe_flows'])}")
    print(f"  平均水头: {np.mean(result['node_heads']):.2f}m")
    print(f"  平均压力: {np.mean(result['node_heads'] - result['node_elevations']):.2f}m")
    print(f"  质量残差: {result['mass_residual']:.6f}")
    print(f"  能量残差: {result['energy_residual']:.6f}")

    return result


def test_objectives():
    """测试目标函数"""
    print("\n" + "="*70)
    print("测试3: 目标函数")
    print("="*70)

    config = create_hanoi_baseline_config()
    obj_func = ObjectiveFunctions(config)

    # 创建测试方案
    solution = {
        'pipe_diameters': {i: 250 for i in range(10)},  # 前10根管扩径
        'original_diameters': {i: 200 for i in range(34)},
    }

    # 模拟水力状态
    hydraulic_state = {
        'node_heads': np.random.uniform(40, 60, 31),
        'node_elevations': np.random.uniform(0, 20, 31),
        'pipe_flows': np.random.uniform(10, 100, 34),
        'pipe_diameters': np.array([250]*10 + [200]*24),
        'mass_residual': 0.001,
        'energy_residual': 0.001,
    }

    # 计算目标函数
    cost, pressure_penalty = obj_func.compute_multi_objectives(solution, hydraulic_state)

    print(f"\n目标函数值:")
    print(f"  成本: {cost:,.0f} 元")
    print(f"  压力惩罚: {pressure_penalty:.4f}")
    print(f"  加权目标: {cost + 1000*pressure_penalty:,.0f}")

    # 评估方案质量
    quality = obj_func.evaluate_solution_quality(solution, hydraulic_state)
    print(f"\n方案质量:")
    print(f"  压力满足率: {quality['pressure_satisfaction_rate']*100:.1f}%")
    print(f"  最低压力: {quality['min_pressure']:.2f}m")
    print(f"  是否可行: {'是' if quality['is_feasible'] else '否'}")


def test_constraints():
    """测试约束条件"""
    print("\n" + "="*70)
    print("测试4: 约束条件")
    print("="*70)

    config = create_hanoi_baseline_config()
    constraints = Constraints(config)

    # 创建测试方案
    solution = {
        'pipe_diameters': {i: 300 for i in range(34)},
        'original_diameters': {i: 200 for i in range(34)},
    }

    hydraulic_state = {
        'node_heads': np.random.uniform(40, 60, 31),
        'node_elevations': np.random.uniform(0, 20, 31),
        'pipe_flows': np.random.uniform(10, 100, 34),
        'pipe_diameters': np.array([300]*34),
        'mass_residual': 0.001,
        'energy_residual': 0.001,
    }

    cost = 3000000  # 300万

    # 检查所有约束
    results = constraints.check_all_constraints(solution, hydraulic_state, cost)

    print(f"\n约束检查结果:")
    print(f"  总体可行性: {'✓ 可行' if results['is_feasible'] else '✗ 不可行'}")
    print(f"\n各项约束:")
    print(f"  预算约束: {'✓' if results['budget']['satisfied'] else '✗'} (成本: {results['budget']['cost']:,.0f} / {results['budget']['limit']:,.0f})")
    print(f"  压力约束: {'✓' if results['pressure']['satisfied'] else '✗'} (低压节点: {results['pressure']['n_low_pressure_nodes']})")
    print(f"  流速约束: {'✓' if results['velocity']['satisfied'] else '✗'}")
    print(f"  物理约束: {'✓' if results['physical']['satisfied'] else '✗'}")
    print(f"  工程约束: {'✓' if results['engineering']['satisfied'] else '✗'}")


def test_solution_generator():
    """测试方案生成器"""
    print("\n" + "="*70)
    print("测试5: 方案生成器")
    print("="*70)

    config = create_hanoi_baseline_config()
    generator = SolutionGenerator(
        n_pipes=config['n_pipes'],
        original_diameters=config['original_diameters'],
        seed=42
    )

    # 生成不同类型的方案
    random_solutions = generator.generate_random_solutions(5)
    upgrade_solutions = generator.generate_upgrade_solutions(5, upgrade_ratio=0.3)
    diverse_solutions = generator.generate_diverse_solutions(10)

    print(f"\n生成的方案:")
    print(f"  随机方案: {len(random_solutions)} 个")
    print(f"  扩径方案: {len(upgrade_solutions)} 个")
    print(f"  多样化方案: {len(diverse_solutions)} 个")

    # 显示一个方案示例
    example = diverse_solutions[0]
    diameters = list(example['pipe_diameters'].values())
    print(f"\n方案示例:")
    print(f"  管径范围: {min(diameters)}-{max(diameters)}mm")
    print(f"  平均管径: {np.mean(diameters):.0f}mm")


def test_end_to_end():
    """端到端测试"""
    print("\n" + "="*70)
    print("测试6: 端到端流程")
    print("="*70)

    # 1. 加载模型
    surrogate = create_necf_surrogate('hanoi', use_simulation=True)

    # 2. 生成方案
    config = create_hanoi_baseline_config()
    generator = SolutionGenerator(
        n_pipes=config['n_pipes'],
        original_diameters=config['original_diameters']
    )
    solutions = generator.generate_diverse_solutions(10)

    # 3. 评估方案
    obj_func = ObjectiveFunctions(config)
    constraints = Constraints(config)

    print(f"\n评估 {len(solutions)} 个方案...")

    results = []
    for i, solution in enumerate(solutions):
        # 预测水力状态
        hydraulic_state = surrogate.predict(solution)

        # 计算目标函数
        cost, pressure_penalty = obj_func.compute_multi_objectives(solution, hydraulic_state)

        # 检查约束
        constraint_results = constraints.check_all_constraints(solution, hydraulic_state, cost)

        results.append({
            'id': i,
            'cost': cost,
            'pressure_penalty': pressure_penalty,
            'is_feasible': constraint_results['is_feasible'],
        })

    # 4. 排序和显示
    results.sort(key=lambda x: x['cost'] + 1000*x['pressure_penalty'])

    print(f"\nTop-5 方案:")
    print(f"{'排名':<6} {'成本(万元)':<12} {'压力惩罚':<12} {'可行性':<8}")
    print("-" * 50)
    for i, r in enumerate(results[:5]):
        feasible = '✓' if r['is_feasible'] else '✗'
        print(f"{i+1:<6} {r['cost']/10000:<12.1f} {r['pressure_penalty']:<12.4f} {feasible:<8}")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*70)
    print("配水系统改造优化框架 - 快速测试")
    print("="*70)

    try:
        test_model_loading()
        test_prediction()
        test_objectives()
        test_constraints()
        test_solution_generator()
        test_end_to_end()

        print("\n" + "="*70)
        print("✓ 所有测试通过！")
        print("="*70)
        print("\n框架已就绪，可以运行完整实验:")
        print("  python main.py --exp a --network hanoi --n_solutions 200")
        print("  python main.py --exp b --network hanoi --pop_size 50 --n_gen 50")

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    run_all_tests()
