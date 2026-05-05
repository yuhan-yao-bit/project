"""
配水系统改造优化项目 - 主入口脚本

快速运行所有实验
"""

import os
import sys
import argparse
from datetime import datetime


def print_banner():
    """打印项目横幅"""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║     配水系统改造优化项目 (WDS Retrofit Optimization)          ║
    ║                                                               ║
    ║     基于NECF物理信息图神经网络的快速优化框架                  ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def run_experiment_a(args):
    """运行实验A：候选方案筛选"""
    print("\n" + "="*70)
    print("运行实验A：候选方案快速筛选实验")
    print("="*70)

    os.chdir('experiments')
    cmd = f"python exp_a_screening.py --network {args.network} --n_solutions {args.n_solutions}"
    print(f"\n执行命令: {cmd}\n")
    os.system(cmd)
    os.chdir('..')


def run_experiment_b(args):
    """运行实验B：优化闭环"""
    print("\n" + "="*70)
    print("运行实验B：优化闭环实验（核心实验）")
    print("="*70)

    os.chdir('experiments')
    cmd = f"python exp_b_optimization.py --network {args.network} --pop_size {args.pop_size} --n_gen {args.n_gen}"
    print(f"\n执行命令: {cmd}\n")
    os.system(cmd)
    os.chdir('..')


def run_experiment_c(args):
    """运行实验C：鲁棒性测试"""
    print("\n" + "="*70)
    print("运行实验C：鲁棒性测试实验")
    print("="*70)

    os.chdir('experiments')
    cmd = f"python exp_c_robustness.py --network {args.network} --pop_size {args.pop_size} --n_gen {args.n_gen}"
    print(f"\n执行命令: {cmd}\n")
    os.system(cmd)
    os.chdir('..')


def run_all_experiments(args):
    """运行所有实验"""
    print("\n" + "="*70)
    print("运行所有实验")
    print("="*70)

    # 实验A
    run_experiment_a(args)

    # 实验B
    run_experiment_b(args)

    # 实验C
    run_experiment_c(args)

    print("\n" + "="*70)
    print("所有实验完成！")
    print("="*70)
    print(f"\n结果保存在: results/")


def show_status():
    """显示项目状态"""
    print("\n" + "="*70)
    print("项目状态")
    print("="*70)

    status = """
    ✅ 优化框架: 已完成
       - 目标函数定义
       - 约束条件
       - 优化问题建模
       - 优化器实现（GA/NSGA-II）

    ✅ 代理模型接口: 已完成
       - NECF模型封装
       - 批量预测
       - 性能测试

    ✅ 评估模块: 已完成
       - EPANET复核
       - 方案排序
       - 误差计算

    ✅ 实验脚本: 已完成
       - 实验A: 候选方案筛选
       - 实验B: 优化闭环
       - 实验C: 鲁棒性测试

    ✅ 文档: 已完成
       - README.md
       - 实验设计文档
       - 快速入门指南

    ⚠️  当前模式: 模拟模式
       - 使用模拟数据测试框架
       - 待连接真实NECF模型

    下一步:
    1. 连接真实NECF模型
    2. 配置真实EPANET
    3. 运行完整实验
    4. 撰写论文
    """
    print(status)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='配水系统改造优化项目',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 显示项目状态
  python main.py --status

  # 运行实验A
  python main.py --exp a --network hanoi --n_solutions 200

  # 运行实验B
  python main.py --exp b --network hanoi --pop_size 50 --n_gen 50

  # 运行实验C
  python main.py --exp c --network hanoi --pop_size 30 --n_gen 30

  # 运行所有实验
  python main.py --exp all --network hanoi
        """
    )

    parser.add_argument('--exp', type=str, choices=['a', 'b', 'c', 'all'],
                        help='运行哪个实验 (a: 筛选, b: 优化, c: 鲁棒性, all: 全部)')
    parser.add_argument('--network', type=str, default='hanoi',
                        help='管网名称 (默认: hanoi)')
    parser.add_argument('--n_solutions', type=int, default=200,
                        help='实验A的候选方案数量 (默认: 200)')
    parser.add_argument('--pop_size', type=int, default=50,
                        help='实验B的种群大小 (默认: 50)')
    parser.add_argument('--n_gen', type=int, default=50,
                        help='实验B的迭代代数 (默认: 50)')
    parser.add_argument('--status', action='store_true',
                        help='显示项目状态')

    args = parser.parse_args()

    # 打印横幅
    print_banner()

    # 显示状态
    if args.status or args.exp is None:
        show_status()
        return

    # 运行实验
    if args.exp == 'a':
        run_experiment_a(args)
    elif args.exp == 'b':
        run_experiment_b(args)
    elif args.exp == 'c':
        run_experiment_c(args)
    elif args.exp == 'all':
        run_all_experiments(args)


if __name__ == '__main__':
    main()
