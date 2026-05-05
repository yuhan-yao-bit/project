"""
优化器模块

实现基于pymoo的多目标优化器（NSGA-II）
"""

import numpy as np
from typing import Dict, List, Optional
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.operators.mutation.pm import PolynomialMutation
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.optimize import minimize
from pymoo.termination import get_termination

from .problem import WDSRetrofitProblem


class WDSOptimizer:
    """
    配水系统改造优化器

    支持：
    1. 多目标优化（NSGA-II）
    2. 单目标优化（GA）
    3. 自定义优化参数
    """

    def __init__(
        self,
        problem: WDSRetrofitProblem,
        algorithm: str = 'nsga2',
        pop_size: int = 100,
        n_gen: int = 100,
        seed: int = 42
    ):
        """
        初始化优化器

        Args:
            problem: 优化问题
            algorithm: 算法类型 ('nsga2' 或 'ga')
            pop_size: 种群大小
            n_gen: 迭代代数
            seed: 随机种子
        """
        self.problem = problem
        self.algorithm_name = algorithm
        self.pop_size = pop_size
        self.n_gen = n_gen
        self.seed = seed

        # 创建算法
        self.algorithm = self._create_algorithm()

        # 终止条件
        self.termination = get_termination("n_gen", n_gen)

    def _create_algorithm(self):
        """创建优化算法"""
        # 采样器
        sampling = IntegerRandomSampling()

        # 交叉算子
        crossover = TwoPointCrossover(prob=0.9)

        # 变异算子
        mutation = PolynomialMutation(prob=0.1, eta=20)

        if self.algorithm_name == 'nsga2':
            # 多目标优化：NSGA-II
            algorithm = NSGA2(
                pop_size=self.pop_size,
                sampling=sampling,
                crossover=crossover,
                mutation=mutation,
                eliminate_duplicates=True
            )
        elif self.algorithm_name == 'ga':
            # 单目标优化：遗传算法
            algorithm = GA(
                pop_size=self.pop_size,
                sampling=sampling,
                crossover=crossover,
                mutation=mutation,
                eliminate_duplicates=True
            )
        else:
            raise ValueError(f"未知算法: {self.algorithm_name}")

        return algorithm

    def optimize(self, verbose: bool = True) -> Dict:
        """
        运行优化

        Args:
            verbose: 是否显示进度

        Returns:
            优化结果字典
        """
        print(f"\n{'='*60}")
        print(f"开始优化: {self.algorithm_name.upper()}")
        print(f"种群大小: {self.pop_size}, 迭代代数: {self.n_gen}")
        print(f"{'='*60}\n")

        # 运行优化
        result = minimize(
            self.problem,
            self.algorithm,
            self.termination,
            seed=self.seed,
            verbose=verbose,
            save_history=True
        )

        print(f"\n{'='*60}")
        print(f"优化完成!")
        print(f"{'='*60}\n")

        # 提取结果
        optimization_result = self._extract_results(result)

        return optimization_result

    def _extract_results(self, result) -> Dict:
        """提取优化结果"""
        if self.algorithm_name == 'nsga2':
            # 多目标：提取Pareto前沿
            X = result.X  # 决策变量
            F = result.F  # 目标函数值

            return {
                'algorithm': self.algorithm_name,
                'X': X,  # Pareto最优解集
                'F': F,  # Pareto前沿
                'n_solutions': len(X),
                'history': result.history,
                'exec_time': result.exec_time,
            }
        else:
            # 单目标：提取最优解
            X = result.X  # 最优决策变量
            F = result.F  # 最优目标值

            return {
                'algorithm': self.algorithm_name,
                'X': X,
                'F': F,
                'history': result.history,
                'exec_time': result.exec_time,
            }

    def get_pareto_front(self, result: Dict, n_select: int = None) -> List[Dict]:
        """
        获取Pareto前沿的方案

        Args:
            result: 优化结果
            n_select: 选择前n个方案（按成本排序）

        Returns:
            方案列表
        """
        if self.algorithm_name != 'nsga2':
            raise ValueError("只有NSGA-II支持Pareto前沿")

        X = result['X']
        F = result['F']

        # 按成本排序
        sorted_indices = np.argsort(F[:, 0])

        if n_select is not None:
            sorted_indices = sorted_indices[:n_select]

        solutions = []
        for idx in sorted_indices:
            solution_indices = X[idx]
            objectives = F[idx]

            # 解码方案
            solution = self.problem._decode_solution(solution_indices)

            solutions.append({
                'solution': solution,
                'cost': objectives[0],
                'pressure_penalty': objectives[1],
            })

        return solutions


class SimpleGeneticAlgorithm:
    """
    简化的遗传算法（不依赖pymoo，用于快速测试）
    """

    def __init__(
        self,
        problem,
        pop_size: int = 50,
        n_gen: int = 50,
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.1,
        seed: int = 42
    ):
        """初始化简单GA"""
        self.problem = problem
        self.pop_size = pop_size
        self.n_gen = n_gen
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.rng = np.random.RandomState(seed)

    def optimize(self) -> Dict:
        """运行优化"""
        from tqdm import tqdm

        # 初始化种群
        population = self._initialize_population()

        # 评估初始种群
        fitness = self._evaluate_population(population)

        best_fitness_history = []
        best_solution = None
        best_fitness_value = float('inf')

        # 进化循环
        for gen in tqdm(range(self.n_gen), desc="优化进度"):
            # 选择
            parents = self._selection(population, fitness)

            # 交叉
            offspring = self._crossover(parents)

            # 变异
            offspring = self._mutation(offspring)

            # 评估后代
            offspring_fitness = self._evaluate_population(offspring)

            # 合并种群
            combined_pop = np.vstack([population, offspring])
            combined_fitness = np.concatenate([fitness, offspring_fitness])

            # 选择下一代
            population, fitness = self._survival_selection(combined_pop, combined_fitness)

            # 记录最优解
            gen_best_idx = np.argmin(fitness)
            gen_best_fitness = fitness[gen_best_idx]

            if gen_best_fitness < best_fitness_value:
                best_fitness_value = gen_best_fitness
                best_solution = population[gen_best_idx].copy()

            best_fitness_history.append(best_fitness_value)

        return {
            'best_solution': best_solution,
            'best_fitness': best_fitness_value,
            'fitness_history': best_fitness_history,
        }

    def _initialize_population(self) -> np.ndarray:
        """初始化种群"""
        n_vars = self.problem.n_pipes
        n_diameters = len(self.problem.standard_diameters)

        population = self.rng.randint(0, n_diameters, size=(self.pop_size, n_vars))
        return population

    def _evaluate_population(self, population: np.ndarray) -> np.ndarray:
        """评估种群"""
        fitness = np.zeros(len(population))

        for i, individual in enumerate(population):
            fitness[i] = self.problem.objective_function(individual)

        return fitness

    def _selection(self, population: np.ndarray, fitness: np.ndarray) -> np.ndarray:
        """锦标赛选择"""
        n_parents = self.pop_size
        parents = np.zeros((n_parents, population.shape[1]), dtype=int)

        for i in range(n_parents):
            # 随机选择两个个体
            idx1, idx2 = self.rng.choice(len(population), 2, replace=False)

            # 选择适应度更好的
            if fitness[idx1] < fitness[idx2]:
                parents[i] = population[idx1]
            else:
                parents[i] = population[idx2]

        return parents

    def _crossover(self, parents: np.ndarray) -> np.ndarray:
        """两点交叉"""
        n_offspring = len(parents)
        offspring = np.zeros_like(parents)

        for i in range(0, n_offspring, 2):
            if i + 1 < n_offspring and self.rng.rand() < self.crossover_rate:
                # 两点交叉
                point1, point2 = sorted(self.rng.choice(parents.shape[1], 2, replace=False))

                offspring[i] = parents[i].copy()
                offspring[i + 1] = parents[i + 1].copy()

                offspring[i, point1:point2] = parents[i + 1, point1:point2]
                offspring[i + 1, point1:point2] = parents[i, point1:point2]
            else:
                offspring[i] = parents[i].copy()
                if i + 1 < n_offspring:
                    offspring[i + 1] = parents[i + 1].copy()

        return offspring

    def _mutation(self, offspring: np.ndarray) -> np.ndarray:
        """变异"""
        n_diameters = len(self.problem.standard_diameters)

        for i in range(len(offspring)):
            for j in range(offspring.shape[1]):
                if self.rng.rand() < self.mutation_rate:
                    offspring[i, j] = self.rng.randint(0, n_diameters)

        return offspring

    def _survival_selection(
        self,
        population: np.ndarray,
        fitness: np.ndarray
    ) -> tuple:
        """生存选择（精英保留）"""
        # 选择适应度最好的pop_size个个体
        sorted_indices = np.argsort(fitness)[:self.pop_size]

        return population[sorted_indices], fitness[sorted_indices]
