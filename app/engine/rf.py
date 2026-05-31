# app/engine/rf.py
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from typing import Dict, Tuple, List, Any
from .base import PositioningEngine

class RandomForestPositioningEngine(PositioningEngine):
    def __init__(self, feature_mode: str = 'hybrid', n_estimators: int = 100):
        """
        :param feature_mode: 'rng', 'rsl', 'hybrid'
        :param n_estimators: 森を作る決定木の数（多いほど高精度だが重い）
        """
        self.feature_mode = feature_mode
        self.n_estimators = n_estimators
        self.anchor_keys = []
        
        # scikit-learnのランダムフォレスト回帰モデル
        self.model = RandomForestRegressor(n_estimators=self.n_estimators, random_state=42)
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

        X = [] # 特徴量（電波データ）
        y = [] # 正解ラベル（X, Y座標）

        for entry in radio_map_data:
            X.append(self._extract_vector(entry["measurements"]))
            y.append(entry["coord"])

        # k-NNのような手動の正規化は不要。RFモデルに学習（Fit）させるだけ
        self.model.fit(X, y)
        self.is_trained = True

    def predict(self, measurements: Dict[str, Dict[str, float]]) -> Tuple[float, float]:
        if not self.is_trained:
            raise RuntimeError("Model has not been trained (Radio map not loaded).")

        # 今の電波状況をベクトル化
        target_vec = np.array([self._extract_vector(measurements)])
        
        # 学習済みモデルで座標を推論
        estimated_coord = self.model.predict(target_vec)[0]
        
        return (float(estimated_coord[0]), float(estimated_coord[1]))