"""
目标函数定义模块

定义配水系统改造优化的目标函数：
1. 成本最小化（主要目标）
2. 压力约束满足（次要目标/惩罚项）
"""

import numpy as np
from typing import Dict, List, Tuple


class ObjectiveFunctions:
    """优化目标函数类"""

    def __init__(self, network_config: Dict):
        """
        初始化目标函数

        Args:
            network_config: 管网配置，包含管段信息、成本参数等
        """
        self.network_config = network_config
        self.pipe_lengths = network_config.get('pipe_lengths', {})
        self.pipe_unit_costs = self._get_pipe_unit_costs()
        self.min_pressure = network_config.get('min_pressure', 30.0)  # 最小压力要求 (m)

    def _get_pipe_unit_costs(self) -> Dict[float, float]:
        """
        获取不同管径的单位成本 (元/米)

        基于实际工程经验的成本模型：
        - 成本与管径呈非线性关系
        - 包含材料成本、施工成本、间接成本

        Returns:
            管径 -> 单位成本的映射
        """
        # 标准管径库 (mm) 及对应单位成本 (元/米)
        # 这些数据可以根据实际工程调整
        standard_diameters = {
            100: 150,    # DN100: 150元/米
            150: 220,    # DN150: 220元/米
            200: 300,    # DN200: 300元/米
            250: 400,    # DN250: 400元/米
            300: 520,    # DN300: 520元/米
            350: 650,    # DN350: 650元/米
            400: 800,    # DN400: 800元/米
            450: 980,    # DN450: 980元/米
            500: 1200,   # DN500: 1200元/米
            600: 1600,   # DN600: 1600元/米
            700: 2100,   # DN700: 2100元/米
            800: 2700,   # DN800: 2700元/米
        }
        return standard_diameters

    def compute_cost(self, solution: Dict) -> float:
        """
        计算改造成本（目标1：最小化）

        Args:
            solution: 改造方案，格式：
                {
                    'pipe_diameters': {pipe_id: new_diameter, ...},
                    'original_diameters': {pipe_id: old_diameter, ...}
                }

        Returns:
            总改造成本（元）
        """
        total_cost = 0.0

        pipe_diameters = solution.get('pipe_diameters', {})
        original_diameters = solution.get('original_diameters', {})

        for pipe_id, new_diameter in pipe_diameters.items():
            old_diameter = original_diameters.get(pipe_id, new_diameter)

            # 只有当管径增大时才计算成本
            if new_diameter > old_diameter:
                pipe_length = self.pipe_lengths.get(pipe_id, 0)
                unit_cost = self.pipe_unit_costs.get(new_diameter, 0)

                # 改造成本 = 管段长度 × 单位成本
                pipe_cost = pipe_length * unit_cost
                total_cost += pipe_cost

        return total_cost

    def compute_pressure_penalty(self, hydraulic_state: Dict) -> float:
        """
        计算压力约束违反惩罚（目标2：最小化）

        Args:
            hydraulic_state: 水力状态，格式：
                {
                    'node_heads': np.ndarray,  # 节点水头 (m)
                    'node_elevations': np.ndarray,  # 节点高程 (m)
                }

        Returns:
            压力违约惩罚值
        """
        node_heads = hydraulic_state.get('node_heads', np.array([]))
        node_elevations = hydraulic_state.get('node_elevations', np.array([]))

        # 计算节点压力 = 水头 - 高程
        node_pressures = node_heads - node_elevations

        # 计算低压违约
        # 惩罚 = Σ max(0, P_min - P_node)²
        violations = np.maximum(0, self.min_pressure - node_pressures)
        penalty = np.sum(violations ** 2)

        return penalty

    def compute_physical_residual_penalty(self, hydraulic_state: Dict) -> float:
        """
        计算物理一致性惩罚（可选目标）

        Args:
            hydraulic_state: 水力状态，包含物理残差

        Returns:
            物理残差惩罚值
        """
        mass_residual = hydraulic_state.get('mass_residual', 0.0)
        energy_residual = hydraulic_state.get('energy_residual', 0.0)

        # 物理残差惩罚
        penalty = mass_residual ** 2 + energy_residual ** 2

        return penalty

    def compute_multi_objectives(
        self,
        solution: Dict,
        hydraulic_state: Dict,
        weights: Dict[str, float] = None
    ) -> Tuple[float, float]:
        """
        计算多目标函数值

        Args:
            solution: 改造方案
            hydraulic_state: 水力状态
            weights: 目标权重（可选）

        Returns:
            (目标1: 成本, 目标2: 压力惩罚)
        """
        # 目标1：成本最小化
        cost = self.compute_cost(solution)

        # 目标2：压力约束满足
        pressure_penalty = self.compute_pressure_penalty(hydraulic_state)

        return cost, pressure_penalty

    def compute_weighted_objective(
        self,
        solution: Dict,
        hydraulic_state: Dict,
        alpha: float = 1.0,
        beta: float = 1000.0,
        gamma: float = 100.0
    ) -> float:
        """
        计算加权单目标函数（用于单目标优化）

        J = α·成本 + β·压力惩罚 + γ·物理残差惩罚

        Args:
            solution: 改造方案
            hydraulic_state: 水力状态
            alpha: 成本权重
            beta: 压力惩罚权重
            gamma: 物理残差惩罚权重

        Returns:
            加权目标函数值
        """
        cost = self.compute_cost(solution)
        pressure_penalty = self.compute_pressure_penalty(hydraulic_state)
        physical_penalty = self.compute_physical_residual_penalty(hydraulic_state)

        objective = alpha * cost + beta * pressure_penalty + gamma * physical_penalty

        return objective

    def evaluate_solution_quality(self, solution: Dict, hydraulic_state: Dict) -> Dict:
        """
        全面评估方案质量

        Args:
            solution: 改造方案
            hydraulic_state: 水力状态

        Returns:
            评估结果字典
        """
        cost = self.compute_cost(solution)
        pressure_penalty = self.compute_pressure_penalty(hydraulic_state)
        physical_penalty = self.compute_physical_residual_penalty(hydraulic_state)

        # 计算压力满足率
        node_heads = hydraulic_state.get('node_heads', np.array([]))
        node_elevations = hydraulic_state.get('node_elevations', np.array([]))
        node_pressures = node_heads - node_elevations

        n_nodes = len(node_pressures)
        n_satisfied = np.sum(node_pressures >= self.min_pressure)
        pressure_satisfaction_rate = n_satisfied / n_nodes if n_nodes > 0 else 0.0

        # 计算最低压力
        min_pressure_value = np.min(node_pressures) if len(node_pressures) > 0 else 0.0

        return {
            'cost': cost,
            'pressure_penalty': pressure_penalty,
            'physical_penalty': physical_penalty,
            'pressure_satisfaction_rate': pressure_satisfaction_rate,
            'min_pressure': min_pressure_value,
            'is_feasible': pressure_penalty < 1e-6,  # 几乎无违约
        }


class CostModel:
    """成本模型类（更详细的成本计算）"""

    @staticmethod
    def compute_pipe_replacement_cost(
        length: float,
        old_diameter: float,
        new_diameter: float,
        unit_cost: float,
        excavation_cost: float = 50.0,  # 开挖成本 (元/米)
        restoration_cost: float = 30.0   # 恢复成本 (元/米)
    ) -> float:
        """
        计算管道更换成本

        Args:
            length: 管段长度 (m)
            old_diameter: 原管径 (mm)
            new_diameter: 新管径 (mm)
            unit_cost: 新管道单位成本 (元/米)
            excavation_cost: 开挖成本 (元/米)
            restoration_cost: 路面恢复成本 (元/米)

        Returns:
            总成本 (元)
        """
        if new_diameter <= old_diameter:
            return 0.0

        # 材料成本
        material_cost = length * unit_cost

        # 施工成本（开挖 + 恢复）
        construction_cost = length * (excavation_cost + restoration_cost)

        # 总成本
        total_cost = material_cost + construction_cost

        return total_cost

    @staticmethod
    def compute_pump_upgrade_cost(
        old_power: float,
        new_power: float,
        unit_cost_per_kw: float = 5000.0  # 泵站改造成本 (元/kW)
    ) -> float:
        """
        计算泵站升级成本

        Args:
            old_power: 原功率 (kW)
            new_power: 新功率 (kW)
            unit_cost_per_kw: 单位功率成本 (元/kW)

        Returns:
            升级成本 (元)
        """
        if new_power <= old_power:
            return 0.0

        power_increase = new_power - old_power
        cost = power_increase * unit_cost_per_kw

        return cost
