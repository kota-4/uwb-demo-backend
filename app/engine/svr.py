# app/engine/svr.py
import numpy as np
from sklearn.svm import SVR
from sklearn.multioutput import MultiOutputRegressor
from sklearn.preprocessing import StandardScaler
from typing import Dict, Tuple, List, Any
from .base import PositioningEngine

class SVRPositioningEngine(PositioningEngine):
    def __init__(self, feature_mode: str = 'hybrid', C: float = 1.0, epsilon: float = 0.1):
        """
        :param feature_mode: 'rng', 'rsl', 'hybrid'
        :param C: ペナルティパラメータ（大きいほど学習データに適合しようとする）
        :param epsilon: 誤差を許容するマージン
        """
        self.feature_mode = feature_mode
        self.anchor_keys = []
        
        # データの正規化用スケーラー
        self.scaler = StandardScaler()
        
        # SVRモデル (RBFカーネルで非線形に対応)
        base_svr = SVR(kernel='rbf', C=C, epsilon=epsilon)
        self.model = MultiOutputRegressor(base_svr)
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

        # SVRは値のスケールに敏感なため、特徴量を標準化 (平均0, 分散1)
        X_scaled = self.scaler.fit_transform(X)

        self.model.fit(X_scaled, y)
        self.is_trained = True

    def predict(self, measurements: Dict[str, Dict[str, float]]) -> Tuple[float, float]:
        if not self.is_trained:
            raise RuntimeError("Model has not been trained.")

        # 入力データも学習時と同じ基準で標準化する
        target_vec = np.array([self._extract_vector(measurements)])
        target_scaled = self.scaler.transform(target_vec)
        
        estimated_coord = self.model.predict(target_scaled)[0]
        return (float(estimated_coord[0]), float(estimated_coord[1]))