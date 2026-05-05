"""
优化问题定义模块

定义配水系统改造优化问题，兼容pymoo框架
"""

import numpy as np
from typing import Dict, List, Optional

# 条件导入pymoo
try:
    from pymoo.core.problem import Problem
    PYMOO_AVAILABLE = True
except ImportError:
    PYMOO_AVAILABLE = False
    # 创建一个虚拟的Problem基类
    class Problem:
        def __init__(self, n_var, n_obj, n_constr, xl, xu):
            self.n_var = n_var
            self.n_obj = n_obj
            self.n_ieq_constr = n_constr
            self.xl = xl
            self.xu = xu

from .objectives import ObjectiveFunctions
from .constraints import Constraints


class WDSRetrofitProblem(Problem):
    """
    配水系统改造优化问题（pymoo格式）

    决策变量：
        - 每个管段的新管径（离散变量）

    目标函数：
        - f1: 改造成本最小化
        - f2: 压力违约惩罚最小化

    约束条件：
        - 预算约束
        - 压力约束
        - 物理约束
    """

    def __init__(
        self,
        network_config: Dict,
        surrogate_model,
        n_pipes: int,
        standard_diameters: List[float] = None,
        use_multi_objective: bool = True
    ):
        """
        初始化优化问题

        Args:
            network_config: 管网配置
            surrogate_model: NECF代理模型
            n_pipes: 管段数量
            standard_diameters: 标准管径列表
            use_multi_objective: 是否使用多目标优化
        """
        self.network_config = network_config
        self.surrogate = surrogate_model
        self.n_pipes = n_pipes

        # 标准管径库
        if standard_diameters is None:
            self.standard_diameters = [100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800]
        else:
            self.standard_diameters = standard_diameters

        self.use_multi_objective = use_multi_objective

        # 初始化目标函数和约束
        self.objectives_func = ObjectiveFunctions(network_config)
        self.constraints_func = Constraints(network_config)

        # 获取原始管径
        self.original_diameters = network_config.get('original_diameters', {})

        # 决策变量：每个管段选择哪个标准管径（索引）
        n_var = n_pipes
        n_obj = 2 if use_multi_objective else 1
        n_constr = 1  # 预算约束

        # 变量下界和上界（管径索引）
        xl = np.zeros(n_var, dtype=int)
        xu = np.ones(n_var, dtype=int) * (len(self.standard_diameters) - 1)

        super().__init__(
            n_var=n_var,
            n_obj=n_obj,
            n_constr=n_constr,
            xl=xl,
            xu=xu,
            vtype=int
        )

    def _evaluate(self, X, out, *args, **kwargs):
        """
        评估函数（pymoo要求的接口）

        Args:
            X: 决策变量矩阵 (n_solutions, n_vars)
            out: 输出字典
        """
        n_solutions = X.shape[0]

        # 初始化输出
        if self.use_multi_objective:
            F = np.zeros((n_solutions, 2))  # 两个目标
        else:
            F = np.zeros((n_solutions, 1))  # 单目标

        G = np.zeros((n_solutions, 1))  # 约束

        # 批量评估
        for i in range(n_solutions):
            solution_indices = X[i]

            # 将索引转换为实际管径
            solution = self._decode_solution(solution_indices)

            # 使用代理模型预测水力状态
            hydraulic_state = self.surrogate.predict(solution)

            # 计算目标函数
            cost, pressure_penalty = self.objectives_func.compute_multi_objectives(
                solution, hydraulic_state
            )

            if self.use_multi_objective:
                F[i, 0] = cost
                F[i, 1] = pressure_penalty
            else:
                # 单目标：加权和
                F[i, 0] = cost + 1000.0 * pressure_penalty

            # 计算约束违反
            budget_ok, budget_violation = self.constraints_func.check_budget_constraint(
                solution, cost
            )
            G[i, 0] = budget_violation

        out["F"] = F
        out["G"] = G

    def _decode_solution(self, solution_indices: np.ndarray) -> Dict:
        """
        将决策变量索引解码为实际方案

        Args:
            solution_indices: 管径索引数组

        Returns:
            方案字典
        """
        pipe_diameters = {}

        for pipe_id in range(self.n_pipes):
            diameter_index = solution_indices[pipe_id]
            new_diameter = self.standard_diameters[diameter_index]
            pipe_diameters[pipe_id] = new_diameter

        solution = {
            'pipe_diameters': pipe_diameters,
            'original_diameters': self.original_diameters,
        }

        return solution

    def evaluate_single_solution(self, solution_indices: np.ndarray) -> Dict:
        """
        评估单个方案（用于分析）

        Args:
            solution_indices: 管径索引数组

        Returns:
            评估结果字典
        """
        solution = self._decode_solution(solution_indices)
        hydraulic_state = self.surrogate.predict(solution)

        # 计算目标函数
        cost, pressure_penalty = self.objectives_func.compute_multi_objectives(
            solution, hydraulic_state
        )

        # 检查约束
        constraint_results = self.constraints_func.check_all_constraints(
            solution, hydraulic_state, cost
        )

        # 评估方案质量
        quality = self.objectives_func.evaluate_solution_quality(
            solution, hydraulic_state
        )

        return {
            'solution': solution,
            'hydraulic_state': hydraulic_state,
            'objectives': {
                'cost': cost,
                'pressure_penalty': pressure_penalty,
            },
            'constraints': constraint_results,
            'quality': quality,
        }


class SimplifiedWDSProblem:
    """
    简化的优化问题（不依赖pymoo，用于快速测试）
    """

    def __init__(
        self,
        network_config: Dict,
        surrogate_model,
        n_pipes: int,
        standard_diameters: List[float] = None
    ):
        """初始化简化问题"""
        self.network_config = network_config
        self.surrogate = surrogate_model
        self.n_pipes = n_pipes

        if standard_diameters is None:
            self.standard_diameters = [100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800]
        else:
            self.standard_diameters = standard_diameters

        self.objectives_func = ObjectiveFunctions(network_config)
        self.constraints_func = Constraints(network_config)
        self.original_diameters = network_config.get('original_diameters', {})

    def generate_random_solution(self) -> np.ndarray:
        """生成随机方案"""
        n_diameters = len(self.standard_diameters)
        solution_indices = np.random.randint(0, n_diameters, size=self.n_pipes)
        return solution_indices

    def decode_solution(self, solution_indices: np.ndarray) -> Dict:
        """解码方案"""
        pipe_diameters = {}
        for pipe_id in range(self.n_pipes):
            diameter_index = solution_indices[pipe_id]
            new_diameter = self.standard_diameters[diameter_index]
            pipe_diameters[pipe_id] = new_diameter

        return {
            'pipe_diameters': pipe_diameters,
            'original_diameters': self.original_diameters,
        }

    def evaluate(self, solution_indices: np.ndarray) -> Dict:
        """评估方案"""
        solution = self.decode_solution(solution_indices)
        hydraulic_state = self.surrogate.predict(solution)

        cost, pressure_penalty = self.objectives_func.compute_multi_objectives(
            solution, hydraulic_state
        )

        constraint_results = self.constraints_func.check_all_constraints(
            solution, hydraulic_state, cost
        )

        return {
            'cost': cost,
            'pressure_penalty': pressure_penalty,
            'is_feasible': constraint_results['is_feasible'],
            'constraint_results': constraint_results,
        }

    def objective_function(self, solution_indices: np.ndarray) -> float:
        """单目标函数（用于简单优化器）"""
        result = self.evaluate(solution_indices)

        # 加权单目标
        obj = result['cost'] + 1000.0 * result['pressure_penalty']

        # 添加约束惩罚
        if not result['is_feasible']:
            obj += 1e6

        return obj
