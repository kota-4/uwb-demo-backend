# tests/test_engine.py
import pytest
from app.engine.knn import KNNPositioningEngine

@pytest.fixture
def dummy_radio_map():
    # 50cmグリッドのダミーデータ作成
    return [
        {"coord": (0, 0),   "measurements": {"A0": 100, "A1": 500, "A2": 500}},
        {"coord": (50, 0),  "measurements": {"A0": 150, "A1": 450, "A2": 450}},
        {"coord": (100, 0), "measurements": {"A0": 200, "A1": 400, "A2": 400}},
        {"coord": (0, 50),  "measurements": {"A0": 120, "A1": 520, "A2": 480}},
    ]

def test_knn_predict_exact_match(dummy_radio_map):
    # k=1 に設定し、完全に一致するデータを入れたらその座標が返るかテスト
    engine = KNNPositioningEngine(k=1)
    engine.load_radio_map(dummy_radio_map)
    
    # (50, 0) と全く同じ測定値
    online_data = {"A0": 150, "A1": 450, "A2": 450}
    x, y = engine.predict(online_data)
    
    assert x == 50.0
    assert y == 0.0

def test_knn_predict_interpolation(dummy_radio_map):
    # k=2 に設定し、(0,0)と(50,0)の中間のようなデータを入れた際の補間テスト
    engine = KNNPositioningEngine(k=2)
    engine.load_radio_map(dummy_radio_map)
    
    # (0, 0) と (50, 0) の中間くらいの測定値
    online_data = {"A0": 125, "A1": 475, "A2": 475}
    x, y = engine.predict(online_data)
    
    # (0,0) と (50,0) の平均である (25.0, 0.0) 付近になるはず
    assert x == 25.0
    assert y == 0.0