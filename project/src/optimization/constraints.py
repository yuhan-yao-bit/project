"""
约束条件定义模块

定义配水系统改造优化的约束条件：
1. 预算约束
2. 压力约束
3. 物理约束
4. 工程约束
"""

import numpy as np
from typing import Dict, List, Tuple


class Constraints:
    """约束条件类"""

    def __init__(self, network_config: Dict):
        """
        初始化约束条件

        Args:
            network_config: 管网配置
        """
        self.network_config = network_config
        self.budget_limit = network_config.get('budget_limit', 1e7)  # 预算上限（元）
        self.min_pressure = network_config.get('min_pressure', 30.0)  # 最小压力（m）
        self.max_pressure = network_config.get('max_pressure', 80.0)  # 最大压力（m）
        self.max_velocity = network_config.get('max_velocity', 3.0)   # 最大流速（m/s）

    def check_budget_constraint(self, solution: Dict, cost: float) -> Tuple[bool, float]:
        """
        检查预算约束

        Args:
            solution: 改造方案
            cost: 方案成本

        Returns:
            (是否满足约束, 违约量)
        """
        violation = max(0, cost - self.budget_limit)
        is_satisfied = violation < 1e-6

        return is_satisfied, violation

    def check_pressure_constraints(self, hydraulic_state: Dict) -> Tuple[bool, Dict]:
        """
        检查压力约束

        Args:
            hydraulic_state: 水力状态

        Returns:
            (是否满足约束, 违约详情)
        """
        node_heads = hydraulic_state.get('node_heads', np.array([]))
        node_elevations = hydraulic_state.get('node_elevations', np.array([]))

        # 计算节点压力
        node_pressures = node_heads - node_elevations

        # 检查最小压力约束
        min_pressure_violations = np.maximum(0, self.min_pressure - node_pressures)
        n_low_pressure = np.sum(min_pressure_violations > 1e-6)

        # 检查最大压力约束
        max_pressure_violations = np.maximum(0, node_pressures - self.max_pressure)
        n_high_pressure = np.sum(max_pressure_violations > 1e-6)

        is_satisfied = (n_low_pressure == 0) and (n_high_pressure == 0)

        violation_details = {
            'n_low_pressure_nodes': int(n_low_pressure),
            'n_high_pressure_nodes': int(n_high_pressure),
            'min_pressure_violation': float(np.sum(min_pressure_violations)),
            'max_pressure_violation': float(np.sum(max_pressure_violations)),
            'min_pressure_value': float(np.min(node_pressures)) if len(node_pressures) > 0 else 0.0,
            'max_pressure_value': float(np.max(node_pressures)) if len(node_pressures) > 0 else 0.0,
        }

        return is_satisfied, violation_details

    def check_velocity_constraints(self, hydraulic_state: Dict) -> Tuple[bool, Dict]:
        """
        检查流速约束

        Args:
            hydraulic_state: 水力状态

        Returns:
            (是否满足约束, 违约详情)
        """
        pipe_flows = hydraulic_state.get('pipe_flows', np.array([]))
        pipe_diameters = hydraulic_state.get('pipe_diameters', np.array([]))

        if len(pipe_flows) == 0 or len(pipe_diameters) == 0:
            return True, {}

        # 计算流速 v = Q / A = Q / (π * (D/2)²)
        pipe_areas = np.pi * (pipe_diameters / 2000) ** 2  # 转换为m²
        pipe_velocities = np.abs(pipe_flows) / (pipe_areas + 1e-10)

        # 检查最大流速约束
        velocity_violations = np.maximum(0, pipe_velocities - self.max_velocity)
        n_violations = np.sum(velocity_violations > 1e-6)

        is_satisfied = n_violations == 0

        violation_details = {
            'n_high_velocity_pipes': int(n_violations),
            'max_velocity_violation': float(np.sum(velocity_violations)),
            'max_velocity_value': float(np.max(pipe_velocities)) if len(pipe_velocities) > 0 else 0.0,
        }

        return is_satisfied, violation_details

    def check_physical_constraints(self, hydraulic_state: Dict) -> Tuple[bool, Dict]:
        """
        检查物理约束（质量守恒、能量守恒）

        Args:
            hydraulic_state: 水力状态

        Returns:
            (是否满足约束, 违约详情)
        """
        mass_residual = hydraulic_state.get('mass_residual', 0.0)
        energy_residual = hydraulic_state.get('energy_residual', 0.0)

        # 物理残差阈值
        mass_threshold = 1e-3
        energy_threshold = 1e-3

        is_satisfied = (abs(mass_residual) < mass_threshold) and \
                      (abs(energy_residual) < energy_threshold)

        violation_details = {
            'mass_residual': float(mass_residual),
            'energy_residual': float(energy_residual),
            'mass_satisfied': abs(mass_residual) < mass_threshold,
            'energy_satisfied': abs(energy_residual) < energy_threshold,
        }

        return is_satisfied, violation_details

    def check_engineering_constraints(self, solution: Dict) -> Tuple[bool, Dict]:
        """
        检查工程约束

        Args:
            solution: 改造方案

        Returns:
            (是否满足约束, 违约详情)
        """
        pipe_diameters = solution.get('pipe_diameters', {})
        original_diameters = solution.get('original_diameters', {})

        violations = []

        for pipe_id, new_diameter in pipe_diameters.items():
            old_diameter = original_diameters.get(pipe_id, new_diameter)

            # 约束1：只能扩径，不能缩径
            if new_diameter < old_diameter:
                violations.append(f"Pipe {pipe_id}: 缩径不允许 ({old_diameter} -> {new_diameter})")

            # 约束2：管径必须是标准管径
            standard_diameters = [100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800]
            if new_diameter not in standard_diameters:
                violations.append(f"Pipe {pipe_id}: 非标准管径 {new_diameter}")

        is_satisfied = len(violations) == 0

        violation_details = {
            'n_violations': len(violations),
            'violations': violations,
        }

        return is_satisfied, violation_details

    def check_all_constraints(
        self,
        solution: Dict,
        hydraulic_state: Dict,
        cost: float
    ) -> Dict:
        """
        检查所有约束条件

        Args:
            solution: 改造方案
            hydraulic_state: 水力状态
            cost: 方案成本

        Returns:
            约束检查结果字典
        """
        # 检查各类约束
        budget_ok, budget_violation = self.check_budget_constraint(solution, cost)
        pressure_ok, pressure_details = self.check_pressure_constraints(hydraulic_state)
        velocity_ok, velocity_details = self.check_velocity_constraints(hydraulic_state)
        physical_ok, physical_details = self.check_physical_constraints(hydraulic_state)
        engineering_ok, engineering_details = self.check_engineering_constraints(solution)

        # 总体可行性
        is_feasible = all([
            budget_ok,
            pressure_ok,
            velocity_ok,
            physical_ok,
            engineering_ok
        ])

        return {
            'is_feasible': is_feasible,
            'budget': {
                'satisfied': budget_ok,
                'violation': budget_violation,
                'cost': cost,
                'limit': self.budget_limit,
            },
            'pressure': {
                'satisfied': pressure_ok,
                **pressure_details,
            },
            'velocity': {
                'satisfied': velocity_ok,
                **velocity_details,
            },
            'physical': {
                'satisfied': physical_ok,
                **physical_details,
            },
            'engineering': {
                'satisfied': engineering_ok,
                **engineering_details,
            },
        }

    def compute_constraint_violation(
        self,
        solution: Dict,
        hydraulic_state: Dict,
        cost: float
    ) -> float:
        """
        计算总约束违反量（用于惩罚函数法）

        Args:
            solution: 改造方案
            hydraulic_state: 水力状态
            cost: 方案成本

        Returns:
            总违反量
        """
        constraint_results = self.check_all_constraints(solution, hydraulic_state, cost)

        total_violation = 0.0

        # 预算违反
        total_violation += constraint_results['budget']['violation']

        # 压力违反
        total_violation += constraint_results['pressure']['min_pressure_violation']
        total_violation += constraint_results['pressure']['max_pressure_violation']

        # 流速违反
        total_violation += constraint_results['velocity'].get('max_velocity_violation', 0.0)

        # 物理违反
        total_violation += abs(constraint_results['physical']['mass_residual'])
        total_violation += abs(constraint_results['physical']['energy_residual'])

        return total_violation
