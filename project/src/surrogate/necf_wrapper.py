"""
NECF代理模型封装模块

提供统一的接口用于优化框架调用NECF模型
"""

# 尝试导入torch
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

import numpy as np
from typing import Dict, Optional, List
import sys
import os

# 添加nec项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../nec'))


class NECFSurrogate:
    """
    NECF代理模型封装类

    提供统一接口用于：
    1. 加载训练好的NECF模型
    2. 快速预测水力状态
    3. 批量评估多个方案
    """

    def __init__(
        self,
        model_path: str,
        network_name: str = 'hanoi',
        device: str = 'cuda' if (TORCH_AVAILABLE and torch.cuda.is_available()) else 'cpu'
    ):
        """
        初始化NECF代理模型

        Args:
            model_path: 模型权重路径
            network_name: 管网名称 (hanoi/ltown/ctown)
            device: 计算设备
        """
        self.model_path = model_path
        self.network_name = network_name
        self.device = device

        # 加载模型
        self.model = self._load_model()
        self.model.eval()

        # 加载网络资产数据
        self.network_assets = self._load_network_assets()

        print(f"[OK] NECF模型已加载: {model_path}")
        print(f"[OK] 网络: {network_name}, 设备: {device}")

    def _load_model(self):
        """加载NECF模型"""
        try:
            # 这里需要根据实际的模型结构导入
            # 示例：from src.models.nec_time_agg import NECTimeAgg
            # model = NECTimeAgg(...)
            # checkpoint = torch.load(self.model_path, map_location=self.device)
            # model.load_state_dict(checkpoint['model_state_dict'])

            # 临时占位符
            print(f"[警告] 模型加载功能待实现，当前使用模拟模式")
            return None

        except Exception as e:
            print(f"[错误] 模型加载失败: {e}")
            return None

    def _load_network_assets(self) -> Dict:
        """加载网络资产数据"""
        try:
            assets_dir = f'../nec/data/assets/{self.network_name}'

            # 加载节点和边的静态属性
            # 示例：
            # node_static = np.load(f'{assets_dir}/node_static.npy')
            # edge_static = np.load(f'{assets_dir}/edge_static_dir.npy')

            # 临时占位符
            return {
                'n_nodes': 31 if self.network_name == 'hanoi' else 0,
                'n_pipes': 34 if self.network_name == 'hanoi' else 0,
            }

        except Exception as e:
            print(f"[警告] 资产数据加载失败: {e}")
            return {}

    def predict(self, solution: Dict) -> Dict:
        """
        预测给定改造方案的水力状态

        Args:
            solution: 改造方案，格式：
                {
                    'pipe_diameters': {pipe_id: diameter, ...},
                    'demands': np.ndarray,  # 节点需求 (可选)
                }

        Returns:
            水力状态字典：
                {
                    'node_heads': np.ndarray,      # 节点水头
                    'node_elevations': np.ndarray, # 节点高程
                    'pipe_flows': np.ndarray,      # 管段流量
                    'pipe_diameters': np.ndarray,  # 管段管径
                    'mass_residual': float,        # 质量守恒残差
                    'energy_residual': float,      # 能量守恒残差
                }
        """
        if self.model is None:
            # 模拟模式：返回随机结果
            return self._simulate_prediction(solution)

        # 实际预测逻辑
        if not TORCH_AVAILABLE:
            return self._simulate_prediction(solution)

        with torch.no_grad():
            # 1. 准备输入数据
            # 2. 模型前向传播
            # 3. 提取预测结果
            pass

        return {}

    def _simulate_prediction(self, solution: Dict) -> Dict:
        """
        模拟预测（用于测试）

        生成合理的随机水力状态
        """
        n_nodes = self.network_assets.get('n_nodes', 31)
        n_pipes = self.network_assets.get('n_pipes', 34)

        # 模拟节点水头（30-60m范围）
        node_heads = np.random.uniform(30, 60, n_nodes)

        # 模拟节点高程（0-20m范围）
        node_elevations = np.random.uniform(0, 20, n_nodes)

        # 模拟管段流量（0-100 L/s范围）
        pipe_flows = np.random.uniform(0, 100, n_pipes)

        # 获取管段管径
        pipe_diameters_dict = solution.get('pipe_diameters', {})
        pipe_diameters = np.array([
            pipe_diameters_dict.get(i, 200) for i in range(n_pipes)
        ])

        # 模拟物理残差（小值）
        mass_residual = np.random.uniform(-0.01, 0.01)
        energy_residual = np.random.uniform(-0.01, 0.01)

        return {
            'node_heads': node_heads,
            'node_elevations': node_elevations,
            'pipe_flows': pipe_flows,
            'pipe_diameters': pipe_diameters,
            'mass_residual': mass_residual,
            'energy_residual': energy_residual,
        }

    def batch_predict(self, solutions: List[Dict]) -> List[Dict]:
        """
        批量预测多个方案

        Args:
            solutions: 方案列表

        Returns:
            水力状态列表
        """
        results = []
        for solution in solutions:
            result = self.predict(solution)
            results.append(result)

        return results

    def get_inference_time(self, solution: Dict) -> float:
        """
        测量单次推理时间

        Args:
            solution: 改造方案

        Returns:
            推理时间（秒）
        """
        import time

        start_time = time.time()
        _ = self.predict(solution)
        end_time = time.time()

        inference_time = end_time - start_time

        return inference_time

    def benchmark_speed(self, n_runs: int = 100) -> Dict:
        """
        性能基准测试

        Args:
            n_runs: 运行次数

        Returns:
            性能统计
        """
        import time

        # 生成测试方案
        test_solution = {
            'pipe_diameters': {i: 200 for i in range(self.network_assets.get('n_pipes', 34))}
        }

        times = []
        for _ in range(n_runs):
            start = time.time()
            _ = self.predict(test_solution)
            end = time.time()
            times.append(end - start)

        times = np.array(times)

        return {
            'mean_time': float(np.mean(times)),
            'std_time': float(np.std(times)),
            'min_time': float(np.min(times)),
            'max_time': float(np.max(times)),
            'median_time': float(np.median(times)),
            'n_runs': n_runs,
        }


class MockNECFSurrogate(NECFSurrogate):
    """
    模拟NECF代理模型（用于测试优化框架）

    不需要实际的模型文件，生成合理的模拟结果
    """

    def __init__(self, network_name: str = 'hanoi'):
        """初始化模拟模型"""
        self.network_name = network_name
        self.device = 'cpu'
        self.model = None

        # 网络规模
        network_sizes = {
            'hanoi': {'n_nodes': 31, 'n_pipes': 34},
            'ltown': {'n_nodes': 785, 'n_pipes': 906},
            'ctown': {'n_nodes': 388, 'n_pipes': 429},
        }

        self.network_assets = network_sizes.get(network_name, {'n_nodes': 31, 'n_pipes': 34})

        print(f"[OK] 模拟NECF模型已初始化: {network_name}")

    def predict(self, solution: Dict) -> Dict:
        """使用模拟预测"""
        return self._simulate_prediction(solution)

    def _simulate_prediction(self, solution: Dict) -> Dict:
        """
        改进的模拟预测

        根据管径变化生成更真实的水力响应
        """
        n_nodes = self.network_assets['n_nodes']
        n_pipes = self.network_assets['n_pipes']

        pipe_diameters_dict = solution.get('pipe_diameters', {})

        # 计算平均管径（用于影响压力）
        diameters = [pipe_diameters_dict.get(i, 200) for i in range(n_pipes)]
        avg_diameter = np.mean(diameters)

        # 管径越大，压力越高（简化模型）
        base_pressure = 30 + (avg_diameter - 200) / 100 * 5
        node_heads = np.random.normal(base_pressure + 10, 5, n_nodes)
        node_elevations = np.random.uniform(0, 20, n_nodes)

        # 确保压力合理
        node_pressures = node_heads - node_elevations
        node_pressures = np.clip(node_pressures, 20, 70)
        node_heads = node_pressures + node_elevations

        # 管段流量
        pipe_flows = np.random.uniform(10, 100, n_pipes)

        # 物理残差（管径越大，残差越小）
        residual_factor = 200 / avg_diameter
        mass_residual = np.random.uniform(-0.01, 0.01) * residual_factor
        energy_residual = np.random.uniform(-0.01, 0.01) * residual_factor

        return {
            'node_heads': node_heads,
            'node_elevations': node_elevations,
            'pipe_flows': pipe_flows,
            'pipe_diameters': np.array(diameters),
            'mass_residual': mass_residual,
            'energy_residual': energy_residual,
        }
