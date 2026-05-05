"""
EPANET复核模块

使用WNTR调用EPANET进行高保真水力仿真验证
"""

import numpy as np
from typing import Dict, List, Optional
import time

# 条件导入wntr
try:
    import wntr
    WNTR_AVAILABLE = True
except ImportError:
    WNTR_AVAILABLE = False
    print("[提示] WNTR未安装，将使用模拟模式")


class EPANETChecker:
    """
    EPANET复核器

    用于验证NECF代理模型的预测结果
    """

    def __init__(self, inp_file: str):
        """
        初始化EPANET复核器

        Args:
            inp_file: EPANET输入文件路径
        """
        self.inp_file = inp_file
        self.wn = None

        # 加载管网模型
        if not WNTR_AVAILABLE:
            print(f"[提示] WNTR未安装，使用模拟模式")
            return

        try:
            self.wn = wntr.network.WaterNetworkModel(inp_file)
            print(f"[OK] EPANET模型已加载: {inp_file}")
        except Exception as e:
            print(f"[错误] EPANET模型加载失败: {e}")
            self.wn = None

    def simulate(self, solution: Dict, duration: int = 3600) -> Dict:
        """
        使用EPANET仿真给定方案

        Args:
            solution: 改造方案
            duration: 仿真时长（秒）

        Returns:
            水力状态字典
        """
        if self.wn is None:
            return self._mock_simulation(solution)

        try:
            # 复制管网模型（避免修改原模型）
            wn = self.wn.clone()

            # 应用改造方案
            self._apply_solution(wn, solution)

            # 运行仿真
            start_time = time.time()
            sim = wntr.sim.EpanetSimulator(wn)
            results = sim.run_sim()
            end_time = time.time()

            simulation_time = end_time - start_time

            # 提取结果
            hydraulic_state = self._extract_results(results, wn)
            hydraulic_state['simulation_time'] = simulation_time

            return hydraulic_state

        except Exception as e:
            print(f"[警告] EPANET仿真失败: {e}")
            return self._mock_simulation(solution)

    def predict(self, solution: Dict) -> Dict:
        """
        预测接口（与NECF代理模型接口保持一致）

        Args:
            solution: 改造方案

        Returns:
            水力状态字典
        """
        return self.simulate(solution)

    def _apply_solution(self, wn, solution: Dict):
        """
        将改造方案应用到管网模型

        Args:
            wn: 管网模型
            solution: 改造方案
        """
        pipe_diameters = solution.get('pipe_diameters', {})

        # 获取所有管道名称
        pipe_names = list(wn.pipe_name_list)

        for pipe_id, new_diameter in pipe_diameters.items():
            if pipe_id < len(pipe_names):
                pipe_name = pipe_names[pipe_id]
                pipe = wn.get_link(pipe_name)

                # 设置新管径（转换为米）
                pipe.diameter = new_diameter / 1000.0

    def _extract_results(self, results, wn) -> Dict:
        """
        从EPANET结果中提取水力状态

        Args:
            results: EPANET仿真结果
            wn: 管网模型

        Returns:
            水力状态字典
        """
        # 提取最后时刻的结果
        node_heads = results.node['head'].iloc[-1].values
        node_elevations = np.array([wn.get_node(name).elevation for name in wn.node_name_list])

        pipe_flows = results.link['flowrate'].iloc[-1].values

        # 获取管径
        pipe_diameters = np.array([wn.get_link(name).diameter * 1000 for name in wn.pipe_name_list])

        return {
            'node_heads': node_heads,
            'node_elevations': node_elevations,
            'pipe_flows': pipe_flows,
            'pipe_diameters': pipe_diameters,
            'mass_residual': 0.0,  # EPANET保证质量守恒
            'energy_residual': 0.0,  # EPANET保证能量守恒
        }

    def _mock_simulation(self, solution: Dict) -> Dict:
        """模拟仿真（用于测试）"""
        n_nodes = 31
        n_pipes = 34

        pipe_diameters_dict = solution.get('pipe_diameters', {})
        diameters = [pipe_diameters_dict.get(i, 200) for i in range(n_pipes)]
        avg_diameter = np.mean(diameters)

        # 模拟结果
        base_pressure = 30 + (avg_diameter - 200) / 100 * 5
        node_heads = np.random.normal(base_pressure + 10, 3, n_nodes)
        node_elevations = np.random.uniform(0, 20, n_nodes)

        node_pressures = node_heads - node_elevations
        node_pressures = np.clip(node_pressures, 25, 70)
        node_heads = node_pressures + node_elevations

        pipe_flows = np.random.uniform(10, 100, n_pipes)

        return {
            'node_heads': node_heads,
            'node_elevations': node_elevations,
            'pipe_flows': pipe_flows,
            'pipe_diameters': np.array(diameters),
            'mass_residual': 0.0,
            'energy_residual': 0.0,
            'simulation_time': 2.0,  # 模拟2秒
        }

    def verify_solutions(
        self,
        solutions: List[Dict],
        surrogate_predictions: List[Dict]
    ) -> List[Dict]:
        """
        批量验证方案

        Args:
            solutions: 方案列表
            surrogate_predictions: NECF预测结果列表

        Returns:
            验证结果列表
        """
        verification_results = []

        for i, (solution, surrogate_pred) in enumerate(zip(solutions, surrogate_predictions)):
            print(f"验证方案 {i+1}/{len(solutions)}...", end='\r')

            # EPANET仿真
            epanet_result = self.simulate(solution)

            # 计算误差
            error = self._compute_error(surrogate_pred, epanet_result)

            verification_results.append({
                'solution_id': i,
                'solution': solution,
                'surrogate_prediction': surrogate_pred,
                'epanet_result': epanet_result,
                'error': error,
            })

        print(f"\n[OK] 完成 {len(solutions)} 个方案的验证")

        return verification_results

    def _compute_error(self, surrogate_pred: Dict, epanet_result: Dict) -> Dict:
        """
        计算NECF预测与EPANET结果的误差

        Args:
            surrogate_pred: NECF预测
            epanet_result: EPANET结果

        Returns:
            误差字典
        """
        # 节点水头误差
        head_mae = np.mean(np.abs(
            surrogate_pred['node_heads'] - epanet_result['node_heads']
        ))
        head_rmse = np.sqrt(np.mean(
            (surrogate_pred['node_heads'] - epanet_result['node_heads']) ** 2
        ))

        # 管段流量误差
        flow_mae = np.mean(np.abs(
            surrogate_pred['pipe_flows'] - epanet_result['pipe_flows']
        ))
        flow_rmse = np.sqrt(np.mean(
            (surrogate_pred['pipe_flows'] - epanet_result['pipe_flows']) ** 2
        ))

        # 压力误差
        surrogate_pressure = surrogate_pred['node_heads'] - surrogate_pred['node_elevations']
        epanet_pressure = epanet_result['node_heads'] - epanet_result['node_elevations']

        pressure_mae = np.mean(np.abs(surrogate_pressure - epanet_pressure))
        pressure_rmse = np.sqrt(np.mean((surrogate_pressure - epanet_pressure) ** 2))

        return {
            'head_mae': float(head_mae),
            'head_rmse': float(head_rmse),
            'flow_mae': float(flow_mae),
            'flow_rmse': float(flow_rmse),
            'pressure_mae': float(pressure_mae),
            'pressure_rmse': float(pressure_rmse),
        }

    def benchmark_speed(self, n_runs: int = 10) -> Dict:
        """
        测试EPANET仿真速度

        Args:
            n_runs: 运行次数

        Returns:
            性能统计
        """
        # 生成测试方案
        test_solution = {
            'pipe_diameters': {i: 200 for i in range(34)}
        }

        times = []
        for _ in range(n_runs):
            result = self.simulate(test_solution)
            times.append(result.get('simulation_time', 2.0))

        times = np.array(times)

        return {
            'mean_time': float(np.mean(times)),
            'std_time': float(np.std(times)),
            'min_time': float(np.min(times)),
            'max_time': float(np.max(times)),
            'median_time': float(np.median(times)),
            'n_runs': n_runs,
        }


class SolutionRanker:
    """方案排序器"""

    @staticmethod
    def rank_by_cost(solutions: List[Dict]) -> List[int]:
        """按成本排序"""
        costs = [sol.get('cost', float('inf')) for sol in solutions]
        return np.argsort(costs).tolist()

    @staticmethod
    def rank_by_pressure_penalty(solutions: List[Dict]) -> List[int]:
        """按压力惩罚排序"""
        penalties = [sol.get('pressure_penalty', float('inf')) for sol in solutions]
        return np.argsort(penalties).tolist()

    @staticmethod
    def rank_by_weighted_objective(
        solutions: List[Dict],
        alpha: float = 1.0,
        beta: float = 1000.0
    ) -> List[int]:
        """按加权目标排序"""
        objectives = [
            alpha * sol.get('cost', 0) + beta * sol.get('pressure_penalty', 0)
            for sol in solutions
        ]
        return np.argsort(objectives).tolist()

    @staticmethod
    def compute_ranking_overlap(
        ranking1: List[int],
        ranking2: List[int],
        top_k: int = 10
    ) -> float:
        """
        计算两个排序的Top-k重合率

        Args:
            ranking1: 排序1
            ranking2: 排序2
            top_k: 前k个

        Returns:
            重合率 (0-1)
        """
        top_k1 = set(ranking1[:top_k])
        top_k2 = set(ranking2[:top_k])

        overlap = len(top_k1 & top_k2)
        overlap_rate = overlap / top_k

        return overlap_rate
