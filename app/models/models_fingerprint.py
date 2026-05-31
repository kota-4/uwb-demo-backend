# app/models/fingerprint.py
from sqlalchemy import Column, Integer, Float, String, Text, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class RadioMap(Base):
    __tablename__ = "radio_map"

    id = Column(Integer, primary_key=True, index=True)
    
    # 座標情報 (RP)
    x = Column(Float, nullable=False, index=True)
    y = Column(Float, nullable=False, index=True)
    
    # 機器情報
    anchor_id = Column(String, nullable=False, index=True)  # 例: taddr または daddr の値
    
    # 主要な測定値（k-NNでよく使うもの）
    distance_m = Column(Float, nullable=True)  # rng
    rssi_dbm = Column(Float, nullable=True)    # rsl または fsl
    
    # 生データ（CIRや将来追加されるAoA、タイムスタンプなどをすべて突っ込む柔軟な箱）
    raw_data = Column(JSON, nullable=False)