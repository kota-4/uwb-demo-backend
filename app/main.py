# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from typing import Dict
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import SessionLocal
from app.crud.crud_fingerprint import get_radio_map_for_engine
from app.engine.knn import KNNPositioningEngine
from app.engine.rf import RandomForestPositioningEngine
from app.engine.gb import GradientBoostingEngine
from app.engine.svr import SVRPositioningEngine
from app.engine.mlp import MLPPositioningEngine

# 測位エンジン（k=3、特徴量は 'rsl' を使用）
# engine = KNNPositioningEngine(k=3, feature_mode='rsl')
# --- ランダムフォレストをテストする場合 ---
engine = RandomForestPositioningEngine(feature_mode='hybrid')
# エンジンを勾配ブースティングに切り替え
# engine = GradientBoostingEngine(feature_mode='hybrid')
# --- SVRをテストする場合 ---
# engine = SVRPositioningEngine(feature_mode='hybrid')
# --- MLPをテストする場合 ---
# engine = MLPPositioningEngine(feature_mode='hybrid', hidden_layer_sizes=(100, 50))

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- サーバー起動時の処理 ---
    print("サーバーを起動します。DBからRadio Mapを読み込んでいます...")
    db = SessionLocal()
    try:
        radio_map_data = get_radio_map_for_engine(db)
        if len(radio_map_data) > 0:
            engine.load_radio_map(radio_map_data)
            print(f"Radio Mapの読み込み完了: {len(radio_map_data)} 地点のRPを学習しました。")
        else:
            print("警告: データベースにRadio Mapのデータがありません。")
    finally:
        db.close()
        
    yield # ここでAPIが稼働します
    
    # --- サーバー終了時の処理 ---
    print("サーバーをシャットダウンします。")

app = FastAPI(title="UWB Fingerprint API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 開発中はとりあえず全て許可。本番ではフロントエンドのURLを指定します。
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ▼▼▼ ここから追加・変更 ▼▼▼ ---

# 1. 最新の座標を保持するためのグローバル変数を追加
latest_location = {"x": 0.0, "y": 0.0}

class MeasurementRequest(BaseModel):
    measurements: Dict[str, Dict[str, float]]

@app.post("/api/predict")
async def predict_location(request: MeasurementRequest):
    global latest_location # ★追加: グローバル変数を更新するために宣言
    try:
        x, y = engine.predict(request.measurements)
        
        # ★追加: バックエンドのコンソールに推定座標を表示（確認用）
        print(f"📍 推定座標: X={x:.2f}, Y={y:.2f}")
        
        # ★追加: 最新の座標をメモリ（変数）に上書き保存
        latest_location = {"x": x, "y": y} 
        
        return {
            "status": "success",
            "estimated_coord": latest_location
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 2. フロントエンドが最新座標を取りに来るための新しいエンドポイント
@app.get("/api/latest_location")
async def get_latest_location():
    """
    フロントエンド（地図アプリ）からのポーリング通信用。
    常に最新の計算結果(x, y)だけを返す。
    """
    return latest_location

# --- ▲▲▲ ここまで追加・変更 ▲▲▲ ---