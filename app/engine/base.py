# app/engine/base.py
from abc import ABC, abstractmethod
from typing import Dict, Tuple, List, Any

class PositioningEngine(ABC):
    """
    測位アルゴリズムの抽象基底クラス。
    今後新しいアルゴリズムを追加する際はこのクラスを継承します。
    """
    
    @abstractmethod
    def load_radio_map(self, radio_map_data: List[Dict[str, Any]]) -> None:
        """
        オフラインフェーズで収集した指紋データベース（Radio Map）を読み込む。
        """
        pass

    @abstractmethod
    def predict(self, measurements: Dict[str, float]) -> Tuple[float, float]:
        """
        オンラインフェーズの測定値を受け取り、推定座標(X, Y)を返す。
        :param measurements: {"Anchor1": 450.0, "Anchor2": 320.0, ...} のような測定値(cm)やRSSI
        :return: 推定座標 (X, Y) ※単位はcm
        """
        pass