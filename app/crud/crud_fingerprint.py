# app/crud/crud_fingerprint.py

import csv
from sqlalchemy.orm import Session
from app.models.models_fingerprint import RadioMap
from typing import List, Dict, Any
import numpy as np

def load_csv_to_db(db: Session, file_path: str, rp_x: float, rp_y: float):
    """
    オフラインで収集したCSVファイルを読み込み、指定した座標(rp_x, rp_y)の
    Fingerprintデータとしてデータベースに一括登録する。
    """
    records = []
    TARGET_TAG_ID = "1677"  # 測位対象となるTagのアドレス
    
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=',') 
        
        for row in reader:
            a_addr = str(row.get("anchor_addr", ""))
            t_addr = str(row.get("tag_addr", ""))
            
            # Tag(1677)が anchor_addr にも tag_addr にも居ない場合（＝Anchor同士の通信）はスキップ
            if a_addr != TARGET_TAG_ID and t_addr != TARGET_TAG_ID:
                continue
            
            # 本当のAnchorのID（Tagじゃない方のアドレス）を取得
            actual_anchor_id = a_addr if a_addr != TARGET_TAG_ID else t_addr
            if not actual_anchor_id:
                actual_anchor_id = "unknown"

            rng = float(row.get("range_m", 0.0))
            rsl = float(row.get("rx_power_dbm", 0.0))
            
            # JSONカラムに保存する生データ辞書
            raw_dict = {
                "session_id": row.get("session_id"),
                "timestamp_ms": row.get("timestamp_ms"),
                "tag_addr": t_addr,
                "anchor_addr": a_addr,
                "fp_power_dbm": float(row.get("fp_power_dbm", 0.0)),
                "range_raw_m": float(row.get("range_raw_m", 0.0)),
                "rxpacc": row.get("rxpacc"),
                "tof_seconds": row.get("tof_seconds"),
                "cir_amplitude_hex": row.get("cir_amplitude_hex"),
                "cir_phase_hex": row.get("cir_phase_hex"),
                "cir_raw_hex": row.get("cir_raw_hex")
            }

            # DBモデルのインスタンス作成
            db_record = RadioMap(
                x=rp_x,
                y=rp_y,
                anchor_id=actual_anchor_id,
                distance_m=rng,
                rssi_dbm=rsl,
                raw_data=raw_dict
            )
            records.append(db_record)

    # 一括登録（Bulk Insert）
    db.add_all(records)
    db.commit()
    print(f"📍 座標 [{rp_x}, {rp_y}] : Tag({TARGET_TAG_ID})の通信のみ {len(records)} 件抽出して登録しました。")


def get_radio_map_for_engine(db: Session) -> List[Dict[str, Any]]:
    """
    データベースからすべてのRadio Mapデータを取得し、エンジン用に
    平均値を計算して整形する関数。
    """
    records = db.query(RadioMap).all()
    
    # 座標 (x, y) と アンカーID ごとに値をリストで集める
    temp_grouped = {}
    for r in records:
        coord = (r.x, r.y)
        if coord not in temp_grouped:
            temp_grouped[coord] = {}
        
        if r.anchor_id not in temp_grouped[coord]:
            temp_grouped[coord][r.anchor_id] = {"rng": [], "rsl": []}
            
        temp_grouped[coord][r.anchor_id]["rng"].append(r.distance_m)
        temp_grouped[coord][r.anchor_id]["rsl"].append(r.rssi_dbm)
        
    # リストに集まった値の「平均値」を計算して最終的なRadio Mapを作る
    result = []
    for coord, anchors in temp_grouped.items():
        measurements = {}
        for anchor_id, vals in anchors.items():
            measurements[anchor_id] = {
                "rng": float(np.mean(vals["rng"])),
                "rsl": float(np.mean(vals["rsl"]))
            }
        result.append({
            "coord": coord,
            "measurements": measurements
        })
        
    return result