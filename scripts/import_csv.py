# scripts/import_csv.py

import sys
import os

# プロジェクトのルートディレクトリをパスに追加（モジュールインポートエラー対策）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, init_db
from app.crud.crud_fingerprint import load_csv_to_db # ※ファイル名に合わせてください

def main():
    print("データベースのテーブルを初期化します...")
    init_db()  # これを実行することで、空の radio_map.db とテーブルが生成されます

    db = SessionLocal()
    try:
        # ==========================================
        # ▼ ここに読み込みたいCSVファイルと座標を指定 ▼
        # ==========================================
        target_files = [
            {"path": "data/0_0.csv", "x": 0.0, "y": 0.0},
            # 必要に応じて追加できます
            {"path": "data/1_0.csv", "x": 1.0, "y": 0.0},
            {"path": "data/2_0.csv", "x": 2.0, "y": 0.0},
            {"path": "data/3_0.csv", "x": 3.0, "y": 0.0},
            {"path": "data/4_0.csv", "x": 4.0, "y": 0.0},
            {"path": "data/5_0.csv", "x": 5.0, "y": 0.0},
            {"path": "data/6_0.csv", "x": 6.0, "y": 0.0},
            {"path": "data/7_0.csv", "x": 7.0, "y": 0.0},

            {"path": "data/7_1.csv", "x": 7.0, "y": 1.0},
            {"path": "data/7_2.csv", "x": 7.0, "y": 2.0},
            {"path": "data/7_3.csv", "x": 7.0, "y": 3.0},
            {"path": "data/7_4.csv", "x": 7.0, "y": 4.0},
            {"path": "data/7_5.csv", "x": 7.0, "y": 5.0}

        ]

        for target in target_files:
            csv_path = target["path"]
            rp_x = target["x"]
            rp_y = target["y"]

            if os.path.exists(csv_path):
                print(f"読み込み開始: {csv_path} -> 座標 [{rp_x}, {rp_y}]")
                load_csv_to_db(db, csv_path, rp_x, rp_y)
            else:
                print(f"[エラー] ファイルが見つかりません: {csv_path}")

    except Exception as e:
        print(f"[エラー] データインポート中に例外が発生しました: {e}")
    finally:
        db.close()
        print("インポート処理が完了しました。")

if __name__ == "__main__":
    main()