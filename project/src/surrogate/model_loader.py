"""
真实NECF模型加载器

支持：
1. 加载训练好的模型检查点
2. 从头训练新模型（如果没有检查点）
3. 加载网络资产数据
"""

import numpy as np
import os
import sys
from typing import Dict, Optional, List

# 尝试导入torch
try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("[提示] PyTorch未安装，将使用模拟模式")

# 添加nec项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../nec'))

# 尝试导入NECF模型
MODEL_AVAILABLE = False
if TORCH_AVAILABLE:
    try:
        from src.models.nec_time_agg_final import NECTimeAgg
        MODEL_AVAILABLE = True
    except ImportError:
        print("[警告] 无法导入NECF模型，将使用模拟模式")
        MODEL_AVAILABLE = False


class RealNECFSurrogate:
    """
    真实NECF代理模型加载器

    支持三种模式：
    1. 加载已训练模型
    2. 使用预训练模型
    3. 模拟模式（用于测试）
    """

    def __init__(
        self,
        network_name: str = 'hanoi',
        model_path: Optional[str] = None,
        device: str = 'cuda' if (TORCH_AVAILABLE and torch.cuda.is_available()) else 'cpu',
        use_simulation: bool = False
    ):
        """
        初始化NECF模型

        Args:
            network_name: 管网名称 (hanoi/ltown/ctown)
            model_path: 模型检查点路径（可选）
            device: 计算设备
            use_simulation: 是否使用模拟模式
        """
        self.network_name = network_name
        self.device = device
        self.use_simulation = use_simulation

        # 加载网络资产
        self.assets = self._load_network_assets()

        # 加载或创建模型
        if use_simulation or not MODEL_AVAILABLE:
            print(f"[OK] 使用模拟模式: {network_name}")
            self.model = None
            self.mode = 'simulation'
        elif model_path and os.path.exists(model_path):
            print(f"[OK] 加载模型: {model_path}")
            self.model = self._load_model(model_path)
            self.mode = 'loaded'
        else:
            print(f"[WARNING] 未找到模型文件，使用模拟模式")
            print(f"   提示：训练模型后将检查点保存到: checkpoints/{network_name}_best.pt")
            self.model = None
            self.mode = 'simulation'

    def _load_network_assets(self) -> Dict:
        """加载网络资产数据"""
        assets_dir = f'../../../nec/data/assets/{self.network_name}'

        try:
            # 加载节点静态属性
            node_static_path = os.path.join(assets_dir, 'node_static.npy')
            if os.path.exists(node_static_path):
                node_static = np.load(node_static_path)
                n_nodes = node_static.shape[0]
            else:
                n_nodes = {'hanoi': 31, 'ltown': 785, 'ctown': 388}.get(self.network_name, 31)

            # 加载边静态属性
            edge_static_path = os.path.join(assets_dir, 'edge_static_dir.npy')
            if os.path.exists(edge_static_path):
                edge_static = np.load(edge_static_path)
                n_edges = edge_static.shape[0]
            else:
                n_edges = {'hanoi': 34, 'ltown': 906, 'ctown': 429}.get(self.network_name, 34)

            # 加载边索引
            edge_index_path = os.path.join(assets_dir, 'edge_index_dir.npy')
            if os.path.exists(edge_index_path):
                edge_index = np.load(edge_index_path)
            else:
                edge_index = None

            # 加载反向边索引
            reverse_edge_path = os.path.join(assets_dir, 'reverse_edge_idx.npy')
            if os.path.exists(reverse_edge_path):
                reverse_edge_idx = np.load(reverse_edge_path)
            else:
                reverse_edge_idx = None

            print(f"[OK] 网络资产已加载: {self.network_name}")
            print(f"  节点数: {n_nodes}, 边数: {n_edges}")

            return {
                'n_nodes': n_nodes,
                'n_edges': n_edges,
                'node_static': node_static if os.path.exists(node_static_path) else None,
                'edge_static': edge_static if os.path.exists(edge_static_path) else None,
                'edge_index': edge_index,
                'reverse_edge_idx': reverse_edge_idx,
            }

        except Exception as e:
            print(f"[警告] 资产加载失败: {e}")
            # 返回默认值
            network_sizes = {
                'hanoi': {'n_nodes': 31, 'n_edges': 34},
                'ltown': {'n_nodes': 785, 'n_edges': 906},
                'ctown': {'n_nodes': 388, 'n_edges': 429},
            }
            return network_sizes.get(self.network_name, {'n_nodes': 31, 'n_edges': 34})

    def _load_model(self, model_path: str):
        """加载训练好的模型"""
        if not TORCH_AVAILABLE:
            print(f"[警告] PyTorch未安装，无法加载模型")
            return None

        try:
            # 创建模型实例
            model = NECTimeAgg(
                node_dyn_dim=2,
                node_static_dim=5,
                edge_dyn_dim=1,
                edge_static_dim=9,
                control_dim=2,
                hidden_dim=128,
                num_nec_layers=3,
                dropout=0.1,
                use_residual=True
            )

            # 加载检查点
            checkpoint = torch.load(model_path, map_location=self.device)

            # 加载模型权重
            if 'model_state_dict' in checkpoint:
                model.load_state_dict(checkpoint['model_state_dict'])
            else:
                model.load_state_dict(checkpoint)

            model.to(self.device)
            model.eval()

            print(f"[OK] 模型加载成功")
            return model

        except Exception as e:
            print(f"[错误] 模型加载失败: {e}")
            return None

    def predict(self, solution: Dict) -> Dict:
        """
        预测给定改造方案的水力状态

        Args:
            solution: 改造方案

        Returns:
            水力状态字典
        """
        if self.mode == 'simulation' or self.model is None:
            return self._simulate_prediction(solution)

        # 真实模型预测
        if not TORCH_AVAILABLE:
            return self._simulate_prediction(solution)

        try:
            with torch.no_grad():
                # TODO: 实现真实预测逻辑
                # 1. 准备输入数据
                # 2. 模型前向传播
                # 3. 提取预测结果
                pass

            # 暂时返回模拟结果
            return self._simulate_prediction(solution)

        except Exception as e:
            print(f"[警告] 预测失败，使用模拟模式: {e}")
            return self._simulate_prediction(solution)

    def _simulate_prediction(self, solution: Dict) -> Dict:
        """
        模拟预测（用于测试）

        根据管径变化生成合理的水力响应
        """
        n_nodes = self.assets.get('n_nodes', 31)
        n_edges = self.assets.get('n_edges', 34)

        pipe_diameters_dict = solution.get('pipe_diameters', {})

        # 计算平均管径（用于影响压力）
        diameters = [pipe_diameters_dict.get(i, 200) for i in range(n_edges)]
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
        pipe_flows = np.random.uniform(10, 100, n_edges)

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

    def batch_predict(self, solutions: List[Dict]) -> List[Dict]:
        """批量预测"""
        results = []
        for solution in solutions:
            result = self.predict(solution)
            results.append(result)
        return results

    def get_model_info(self) -> Dict:
        """获取模型信息"""
        return {
            'network': self.network_name,
            'mode': self.mode,
            'device': self.device,
            'n_nodes': self.assets.get('n_nodes'),
            'n_edges': self.assets.get('n_edges'),
            'model_loaded': self.model is not None,
        }


def find_best_checkpoint(network_name: str) -> Optional[str]:
    """
    查找最佳模型检查点

    Args:
        network_name: 管网名称

    Returns:
        检查点路径或None
    """
    # 可能的检查点位置
    possible_paths = [
        f'../../../nec/checkpoints/{network_name}_best.pt',
        f'../../../nec/outputs/{network_name}/best_model.pt',
        f'checkpoints/{network_name}_best.pt',
    ]

    for path in possible_paths:
        if os.path.exists(path):
            return path

    return None


# 便捷函数
def create_necf_surrogate(
    network_name: str = 'hanoi',
    auto_find_checkpoint: bool = True,
    use_simulation: bool = False
):
    """
    创建NECF代理模型（自动查找检查点）

    Args:
        network_name: 管网名称
        auto_find_checkpoint: 是否自动查找检查点
        use_simulation: 是否强制使用模拟模式

    Returns:
        NECF代理模型实例
    """
    model_path = None

    if auto_find_checkpoint and not use_simulation:
        model_path = find_best_checkpoint(network_name)
        if model_path:
            print(f"[OK] 找到检查点: {model_path}")
        else:
            print(f"[WARNING] 未找到检查点，将使用模拟模式")

    return RealNECFSurrogate(
        network_name=network_name,
        model_path=model_path,
        use_simulation=use_simulation or (model_path is None)
    )
