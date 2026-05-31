# app/engine/gb.py
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from typing import Dict, Tuple, List, Any
from .base import PositioningEngine

class GradientBoostingEngine(PositioningEngine):
    def __init__(self, feature_mode: str = 'hybrid', n_estimators: int = 100):
        """
        :param feature_mode: 'rng', 'rsl', 'hybrid'
        :param n_estimators: 修正を繰り返す回数（学習の深さ）
        """
        self.feature_mode = feature_mode
        self.anchor_keys = []
        
        # XとYの2つの座標を同時に予測するために MultiOutputRegressor で包む
        base_model = GradientBoostingRegressor(n_estimators=n_estimators, learning_rate=0.1, max_depth=4, random_state=42)
        self.model = MultiOutputRegressor(base_model)
        self.is_trained = False

    def _extract_vector(self, measurements: Dict[str, Dict[str, float]]) -> list:
        vec = []
        for key in self.anchor_keys:
            data = measurements.get(key, {})
            # 欠損値
            if self.feature_mode in ['rng', 'hybrid']:
                vec.append(data.get('rng', 100.0))
            if self.feature_mode in ['rsl', 'hybrid']:
                vec.append(data.get('rsl', -100.0))
        return vec

    def load_radio_map(self, radio_map_data: List[Dict[str, Any]]) -> None:
        if not radio_map_data:
            raise ValueError("Radio map data is empty.")

        keys_set = set()
        for entry in radio_map_data:
            keys_set.update(entry["measurements"].keys())
        self.anchor_keys = sorted(list(keys_set))

        X = [] # 特徴量
        y = [] # 座標 (X, Y)

        for entry in radio_map_data:
            X.append(self._extract_vector(entry["measurements"]))
            y.append(entry["coord"])

        # 勾配ブースティングモデルに学習させる
        self.model.fit(X, y)
        self.is_trained = True

    def predict(self, measurements: Dict[str, Dict[str, float]]) -> Tuple[float, float]:
        if not self.is_trained:
            raise RuntimeError("Model has not been trained.")

        target_vec = np.array([self._extract_vector(measurements)])
        estimated_coord = self.model.predict(target_vec)[0]
        
        return (float(estimated_coord[0]), float(estimated_coord[1]))