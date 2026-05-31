# app/engine/knn.py
import numpy as np
from typing import Dict, Tuple, List, Any
from .base import PositioningEngine

class KNNPositioningEngine(PositioningEngine):
    def __init__(self, k: int = 3, feature_mode: str = 'hybrid'):
        """
        :param feature_mode: 'rng'(距離のみ), 'rsl'(信号強度のみ), 'hybrid'(両方)
        """
        self.k = k
        self.feature_mode = feature_mode
        self.anchor_keys = []
        
        # データ行列と正規化用パラメータ
        self.features = None
        self.coordinates = None
        self.mean = None
        self.std = None

    def _extract_vector(self, measurements: Dict[str, Dict[str, float]]) -> list:
        """
        1地点の測定値辞書から、設定されたモードに従って1次元リスト（ベクトル）を生成する
        """
        vec = []
        for key in self.anchor_keys:
            data = measurements.get(key, {})
            # 欠損値のデフォルト: rngは遠い距離(例: 100m)、rslは微弱な信号(例: -100dBm)とする
            if self.feature_mode in ['rng', 'hybrid']:
                vec.append(data.get('rng', 100.0))
            if self.feature_mode in ['rsl', 'hybrid']:
                vec.append(data.get('rsl', -100.0))
        return vec

    def load_radio_map(self, radio_map_data: List[Dict[str, Any]]) -> None:
        if not radio_map_data:
            raise ValueError("Radio map data is empty.")

        # 全アンカーIDを抽出して固定ソート
        keys_set = set()
        for entry in radio_map_data:
            keys_set.update(entry["measurements"].keys())
        self.anchor_keys = sorted(list(keys_set))

        features_list = []
        coords_list = []

        for entry in radio_map_data:
            vec = self._extract_vector(entry["measurements"])
            features_list.append(vec)
            coords_list.append(entry["coord"])

        raw_features = np.array(features_list)
        self.coordinates = np.array(coords_list)

        # ハイブリッド等のために標準化（Standardization）パラメータを計算して保存
        self.mean = np.mean(raw_features, axis=0)
        self.std = np.std(raw_features, axis=0)
        # ゼロ除算防止
        self.std[self.std == 0] = 1e-6 

        # 特徴量行列を正規化して保持
        self.features = (raw_features - self.mean) / self.std

    def predict(self, measurements: Dict[str, Dict[str, float]]) -> Tuple[float, float]:
        if self.features is None:
            raise RuntimeError("Radio map has not been loaded yet.")

        # オンラインデータもRadio Map作成時と全く同じ平均・標準偏差で正規化する
        raw_vec = np.array(self._extract_vector(measurements))
        target_vec = (raw_vec - self.mean) / self.std

        # ユークリッド距離を計算
        distances = np.linalg.norm(self.features - target_vec, axis=1)

        # 近い順にk個取得
        nearest_indices = np.argsort(distances)[:self.k]
        nearest_coords = self.coordinates[nearest_indices]

        # 単純な平均 (k-NN)
        estimated_coord = np.mean(nearest_coords, axis=0)
        
        return (float(estimated_coord[0]), float(estimated_coord[1]))