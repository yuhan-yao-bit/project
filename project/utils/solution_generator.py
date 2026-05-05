"""
候选方案生成器

用于生成多样化的改造方案用于筛选实验
"""

import numpy as np
from typing import Dict, List, Optional


class SolutionGenerator:
    """候选方案生成器"""

    def __init__(
        self,
        n_pipes: int,
        original_diameters: Dict[int, float],
        standard_diameters: List[float] = None,
        seed: int = 42
    ):
        """
        初始化方案生成器

        Args:
            n_pipes: 管段数量
            original_diameters: 原始管径字典
            standard_diameters: 标准管径列表
            seed: 随机种子
        """
        self.n_pipes = n_pipes
        self.original_diameters = original_diameters

        if standard_diameters is None:
            self.standard_diameters = [100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800]
        else:
            self.standard_diameters = standard_diameters

        self.rng = np.random.RandomState(seed)

    def generate_random_solutions(self, n_solutions: int) -> List[Dict]:
        """
        生成随机改造方案

        Args:
            n_solutions: 方案数量

        Returns:
            方案列表
        """
        solutions = []

        for _ in range(n_solutions):
            pipe_diameters = {}

            for pipe_id in range(self.n_pipes):
                # 随机选择一个标准管径
                new_diameter = self.rng.choice(self.standard_diameters)
                pipe_diameters[pipe_id] = new_diameter

            solution = {
                'pipe_diameters': pipe_diameters,
                'original_diameters': self.original_diameters,
            }

            solutions.append(solution)

        return solutions

    def generate_upgrade_solutions(
        self,
        n_solutions: int,
        upgrade_ratio: float = 0.3
    ) -> List[Dict]:
        """
        生成扩径方案（只改造部分管段）

        Args:
            n_solutions: 方案数量
            upgrade_ratio: 改造管段比例

        Returns:
            方案列表
        """
        solutions = []

        for _ in range(n_solutions):
            pipe_diameters = self.original_diameters.copy()

            # 随机选择要改造的管段
            n_upgrade = int(self.n_pipes * upgrade_ratio)
            upgrade_pipes = self.rng.choice(self.n_pipes, n_upgrade, replace=False)

            for pipe_id in upgrade_pipes:
                old_diameter = self.original_diameters.get(pipe_id, 200)

                # 选择更大的管径
                larger_diameters = [d for d in self.standard_diameters if d > old_diameter]
                if larger_diameters:
                    new_diameter = self.rng.choice(larger_diameters)
                    pipe_diameters[pipe_id] = new_diameter

            solution = {
                'pipe_diameters': pipe_diameters,
                'original_diameters': self.original_diameters,
            }

            solutions.append(solution)

        return solutions

    def generate_targeted_solutions(
        self,
        n_solutions: int,
        critical_pipes: List[int] = None
    ) -> List[Dict]:
        """
        生成针对关键管段的改造方案

        Args:
            n_solutions: 方案数量
            critical_pipes: 关键管段列表

        Returns:
            方案列表
        """
        if critical_pipes is None:
            # 默认选择前30%的管段作为关键管段
            critical_pipes = list(range(int(self.n_pipes * 0.3)))

        solutions = []

        for _ in range(n_solutions):
            pipe_diameters = self.original_diameters.copy()

            # 优先改造关键管段
            for pipe_id in critical_pipes:
                if self.rng.rand() > 0.3:  # 70%概率改造
                    old_diameter = self.original_diameters.get(pipe_id, 200)
                    larger_diameters = [d for d in self.standard_diameters if d > old_diameter]
                    if larger_diameters:
                        new_diameter = self.rng.choice(larger_diameters)
                        pipe_diameters[pipe_id] = new_diameter

            solution = {
                'pipe_diameters': pipe_diameters,
                'original_diameters': self.original_diameters,
            }

            solutions.append(solution)

        return solutions

    def generate_budget_constrained_solutions(
        self,
        n_solutions: int,
        budget_limit: float,
        pipe_lengths: Dict[int, float],
        unit_costs: Dict[float, float]
    ) -> List[Dict]:
        """
        生成满足预算约束的方案

        Args:
            n_solutions: 方案数量
            budget_limit: 预算上限
            pipe_lengths: 管段长度字典
            unit_costs: 单位成本字典

        Returns:
            方案列表
        """
        solutions = []

        for _ in range(n_solutions):
            pipe_diameters = self.original_diameters.copy()
            current_cost = 0.0

            # 随机排列管段顺序
            pipe_order = self.rng.permutation(self.n_pipes)

            for pipe_id in pipe_order:
                old_diameter = self.original_diameters.get(pipe_id, 200)
                pipe_length = pipe_lengths.get(pipe_id, 1000)

                # 尝试升级到更大管径
                larger_diameters = [d for d in self.standard_diameters if d > old_diameter]

                for new_diameter in larger_diameters:
                    upgrade_cost = pipe_length * unit_costs.get(new_diameter, 300)

                    if current_cost + upgrade_cost <= budget_limit:
                        if self.rng.rand() > 0.5:  # 50%概率选择升级
                            pipe_diameters[pipe_id] = new_diameter
                            current_cost += upgrade_cost
                            break

            solution = {
                'pipe_diameters': pipe_diameters,
                'original_diameters': self.original_diameters,
                'cost': current_cost,
            }

            solutions.append(solution)

        return solutions

    def generate_diverse_solutions(
        self,
        n_solutions: int,
        strategy_weights: Dict[str, float] = None
    ) -> List[Dict]:
        """
        生成多样化的方案集合

        Args:
            n_solutions: 方案数量
            strategy_weights: 各策略权重

        Returns:
            方案列表
        """
        if strategy_weights is None:
            strategy_weights = {
                'random': 0.3,
                'upgrade': 0.4,
                'targeted': 0.3,
            }

        solutions = []

        # 按权重分配各策略的方案数
        n_random = int(n_solutions * strategy_weights.get('random', 0.3))
        n_upgrade = int(n_solutions * strategy_weights.get('upgrade', 0.4))
        n_targeted = n_solutions - n_random - n_upgrade

        # 生成各类方案
        solutions.extend(self.generate_random_solutions(n_random))
        solutions.extend(self.generate_upgrade_solutions(n_upgrade))
        solutions.extend(self.generate_targeted_solutions(n_targeted))

        # 打乱顺序
        self.rng.shuffle(solutions)

        return solutions

    def mutate_solution(self, solution: Dict, mutation_rate: float = 0.1) -> Dict:
        """
        变异方案（用于遗传算法）

        Args:
            solution: 原方案
            mutation_rate: 变异率

        Returns:
            变异后的方案
        """
        pipe_diameters = solution['pipe_diameters'].copy()

        for pipe_id in range(self.n_pipes):
            if self.rng.rand() < mutation_rate:
                # 随机改变管径
                new_diameter = self.rng.choice(self.standard_diameters)
                pipe_diameters[pipe_id] = new_diameter

        mutated_solution = {
            'pipe_diameters': pipe_diameters,
            'original_diameters': self.original_diameters,
        }

        return mutated_solution

    def crossover_solutions(
        self,
        solution1: Dict,
        solution2: Dict,
        crossover_rate: float = 0.5
    ) -> Dict:
        """
        交叉两个方案（用于遗传算法）

        Args:
            solution1: 方案1
            solution2: 方案2
            crossover_rate: 交叉率

        Returns:
            交叉后的方案
        """
        pipe_diameters = {}

        for pipe_id in range(self.n_pipes):
            if self.rng.rand() < crossover_rate:
                pipe_diameters[pipe_id] = solution1['pipe_diameters'][pipe_id]
            else:
                pipe_diameters[pipe_id] = solution2['pipe_diameters'][pipe_id]

        offspring = {
            'pipe_diameters': pipe_diameters,
            'original_diameters': self.original_diameters,
        }

        return offspring


def create_hanoi_baseline_config() -> Dict:
    """
    创建Hanoi网络的基准配置

    Returns:
        配置字典
    """
    # Hanoi网络有34根管道
    n_pipes = 34

    # 原始管径（假设都是200mm）
    original_diameters = {i: 200 for i in range(n_pipes)}

    # 管段长度（简化，实际应从.inp文件读取）
    pipe_lengths = {i: 1000 for i in range(n_pipes)}

    return {
        'n_pipes': n_pipes,
        'original_diameters': original_diameters,
        'pipe_lengths': pipe_lengths,
        'min_pressure': 30.0,
        'budget_limit': 5000000,  # 500万元
    }
