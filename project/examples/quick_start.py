#!/usr/bin/env python
"""
一键启动脚本 - 运行小规模测试

快速验证框架是否正常工作
"""

import os
import sys
import subprocess

def print_header(text):
    """打印标题"""
    print("\n" + "="*70)
    print(text)
    print("="*70 + "\n")

def run_command(cmd, description):
    """运行命令"""
    print(f"[运行] {description}")
    print(f"[命令] {cmd}\n")

    result = subprocess.run(cmd, shell=True, capture_output=False, text=True)

    if result.returncode == 0:
        print(f"\n[成功] {description}")
        return True
    else:
        print(f"\n[失败] {description}")
        return False

def main():
    """主函数"""
    print_header("配水系统改造优化框架 - 一键启动测试")

    # 检查当前目录
    if not os.path.exists('test_structure.py'):
        print("[错误] 请在project目录下运行此脚本")
        print("正确命令: cd /d/ppo/project && python quick_start.py")
        return

    print("本脚本将运行以下测试:")
    print("  1. 项目结构验证")
    print("  2. 小规模实验A (10个方案, ~30秒)")
    print("  3. 小规模实验B (10代优化, ~5分钟)")
    print("\n总预计时间: ~6分钟")
    print("\n开始运行...\n")

    # 测试1: 结构验证
    print_header("测试1: 项目结构验证")
    if not run_command("python test_structure.py", "结构验证"):
        print("\n[提示] 结构验证失败，但可以继续运行实验")

    # 测试2: 实验A小规模
    print_header("测试2: 实验A - 候选方案筛选 (10个方案)")
    success_a = run_command(
        "python experiments/exp_a_screening.py --network hanoi --n_solutions 10",
        "实验A"
    )

    if success_a:
        print("\n[结果] 查看结果:")
        print("  - 数据: results/exp_a_screening/screening_results.csv")
        print("  - 统计: results/exp_a_screening/statistics.csv")
        print("  - 图表: results/exp_a_screening/screening_results.png")

    # 测试3: 实验B小规模
    print_header("测试3: 实验B - 优化闭环 (10代优化)")
    print("[提示] 此测试需要约5分钟，请耐心等待...\n")

    success_b = run_command(
        "python experiments/exp_b_optimization.py --network hanoi --pop_size 20 --n_gen 10",
        "实验B"
    )

    if success_b:
        print("\n[结果] 查看结果:")
        print("  - 对比: results/exp_b_optimization/optimization_comparison.csv")
        print("  - 历史: results/exp_b_optimization/convergence_history.csv")
        print("  - 图表: results/exp_b_optimization/optimization_comparison.png")

    # 总结
    print_header("测试完成总结")

    if success_a and success_b:
        print("[成功] 所有测试通过！框架运行正常。\n")
        print("下一步:")
        print("  1. 查看结果文件: cd results/")
        print("  2. 运行完整实验A: python main.py --exp a --n_solutions 200")
        print("  3. 运行完整实验B: python main.py --exp b --pop_size 50 --n_gen 50")
        print("\n详细说明请查看: GETTING_STARTED.md")
    else:
        print("[警告] 部分测试失败")
        if not success_a:
            print("  - 实验A失败")
        if not success_b:
            print("  - 实验B失败")
        print("\n请检查错误信息并查看 GETTING_STARTED.md")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[中断] 用户取消测试")
    except Exception as e:
        print(f"\n[错误] {e}")
        import traceback
        traceback.print_exc()
