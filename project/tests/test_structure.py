"""
简单测试脚本 - 验证项目结构

不依赖外部包，只检查文件和模块是否存在
"""

import os
import sys

def check_file_exists(filepath, description):
    """检查文件是否存在"""
    exists = os.path.exists(filepath)
    status = "[OK]" if exists else "[FAIL]"
    print(f"  {status} {description}: {filepath}")
    return exists

def test_project_structure():
    """测试项目结构"""
    print("\n" + "="*70)
    print("测试1: 项目结构")
    print("="*70)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    files_to_check = [
        ("src/surrogate/necf_wrapper.py", "NECF模型封装"),
        ("src/surrogate/model_loader.py", "模型加载器"),
        ("src/optimization/objectives.py", "目标函数"),
        ("src/optimization/constraints.py", "约束条件"),
        ("src/optimization/problem.py", "优化问题"),
        ("src/optimization/optimizer.py", "优化器"),
        ("src/evaluation/epanet_checker.py", "EPANET复核"),
        ("utils/solution_generator.py", "方案生成器"),
        ("experiments/exp_a_screening.py", "实验A脚本"),
        ("experiments/exp_b_optimization.py", "实验B脚本"),
        ("main.py", "主入口"),
        ("requirements.txt", "依赖列表"),
    ]

    all_exist = True
    for filepath, desc in files_to_check:
        full_path = os.path.join(base_dir, filepath)
        exists = check_file_exists(full_path, desc)
        all_exist = all_exist and exists

    return all_exist

def test_imports():
    """测试模块导入"""
    print("\n" + "="*70)
    print("测试2: 模块导入")
    print("="*70)

    modules_to_test = [
        ("src.surrogate.necf_wrapper", "NECF封装"),
        ("src.surrogate.model_loader", "模型加载器"),
        ("src.optimization.objectives", "目标函数"),
        ("src.optimization.constraints", "约束条件"),
        ("src.optimization.problem", "优化问题"),
        ("src.optimization.optimizer", "优化器"),
        ("src.evaluation.epanet_checker", "EPANET复核"),
        ("utils.solution_generator", "方案生成器"),
    ]

    all_imported = True
    for module_name, desc in modules_to_test:
        try:
            __import__(module_name)
            print(f"  [OK] {desc}: {module_name}")
        except ImportError as e:
            print(f"  [FAIL] {desc}: {module_name} - {e}")
            all_imported = False

    return all_imported

def count_code_lines():
    """统计代码行数"""
    print("\n" + "="*70)
    print("测试3: 代码统计")
    print("="*70)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    total_lines = 0
    file_count = 0

    for root, dirs, files in os.walk(base_dir):
        # 跳过__pycache__
        if '__pycache__' in root:
            continue

        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = len(f.readlines())
                        total_lines += lines
                        file_count += 1
                except:
                    pass

    print(f"  Python文件数: {file_count}")
    print(f"  总代码行数: {total_lines}")

    return total_lines > 0

def check_documentation():
    """检查文档"""
    print("\n" + "="*70)
    print("测试4: 文档检查")
    print("="*70)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    docs = [
        ("README.md", "项目说明"),
        ("PROJECT_SUMMARY.md", "项目总结"),
        ("docs/EXPERIMENT_DESIGN.md", "实验设计"),
        ("docs/QUICKSTART.md", "快速入门"),
    ]

    all_exist = True
    for filepath, desc in docs:
        full_path = os.path.join(base_dir, filepath)
        exists = check_file_exists(full_path, desc)
        all_exist = all_exist and exists

    return all_exist

def main():
    """主函数"""
    print("\n" + "="*70)
    print("配水系统改造优化框架 - 结构验证")
    print("="*70)

    results = []

    # 运行测试
    results.append(("项目结构", test_project_structure()))
    results.append(("模块导入", test_imports()))
    results.append(("代码统计", count_code_lines()))
    results.append(("文档检查", check_documentation()))

    # 总结
    print("\n" + "="*70)
    print("测试总结")
    print("="*70)

    all_passed = True
    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status}: {test_name}")
        all_passed = all_passed and passed

    if all_passed:
        print("\n" + "="*70)
        print("[SUCCESS] All tests passed! Framework is ready.")
        print("="*70)
        print("\nNext steps:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Run full test: python test_framework.py")
        print("  3. Run experiments: python main.py --exp a")
    else:
        print("\n" + "="*70)
        print("[ERROR] Some tests failed, please check project structure")
        print("="*70)

if __name__ == '__main__':
    main()
