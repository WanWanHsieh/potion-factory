"""建表並匯入假資料。可以重複執行，每次都會清空 potion 這個 schema 再重建。"""

import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import settings

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"

with psycopg.connect(settings.database_url, autocommit=True) as conn:
    for path in sorted(SQL_DIR.glob("*.sql")):
        conn.execute(path.read_text(encoding="utf-8"))
        print("完成", path.name)
    count = conn.execute("SELECT count(*) FROM potion.work_orders").fetchone()[0]
    print(f"資料庫準備好了，共有 {count} 張熬製單")
