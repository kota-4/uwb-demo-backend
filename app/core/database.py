# app/core/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.models_fingerprint import Base

# SQLiteのデータベースファイル名（プロジェクトのルートディレクトリに作成されます）
SQLALCHEMY_DATABASE_URL = "sqlite:///./radio_map.db"

# SQLite固有の設定（複数スレッドからのアクセスを許可）
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """データベースとテーブルを作成する関数"""
    Base.metadata.create_all(bind=engine)