# app/engine/mlp.py
import numpy as np
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from typing import Dict, Tuple, List, Any
from .base import PositioningEngine

class MLPPositioningEngine(PositioningEngine):
    def __init__(self, feature_mode: str = 'hybrid', hidden_layer_sizes: tuple = (100, 50)):
        """
        :param feature_mode: 'rng', 'rsl', 'hybrid'
        :param hidden_layer_sizes: 隠れ層のネットワーク構造（例: 1層目100ノード、2層目50ノード）
        """
        self.feature_mode = feature_mode
        self.anchor_keys = []
        
        self.scaler = StandardScaler()
        
        # MLPモデル (最大1000回学習、早期終了あり)
        self.model = MLPRegressor(
            hidden_layer_sizes=hidden_layer_sizes, 
            activation='relu', 
            solver='adam', 
            max_iter=1000, 
            random_state=42
        )
        self.is_trained = False

    def _extract_vector(self, measurements: Dict[str, Dict[str, float]]) -> list:
        vec = []
        for key in self.anchor_keys:
            data = measurements.get(key, {})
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

        X = []
        y = []

        for entry in radio_map_data:
            X.append(self._extract_vector(entry["measurements"]))
            y.append(entry["coord"])

        # MLPもスケールに非常に敏感なため標準化が必須
        X_scaled = self.scaler.fit_transform(X)

        self.model.fit(X_scaled, y)
        self.is_trained = True

    def predict(self, measurements: Dict[str, Dict[str, float]]) -> Tuple[float, float]:
        if not self.is_trained:
            raise RuntimeError("Model has not been trained.")

        target_vec = np.array([self._extract_vector(measurements)])
        target_scaled = self.scaler.transform(target_vec)
        
        estimated_coord = self.model.predict(target_scaled)[0]
        return (float(estimated_coord[0]), float(estimated_coord[1]))