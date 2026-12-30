"""資料庫連線池。API 用 Depends(get_conn) 取得一條連線，用完會自動還回去。"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from psycopg import Connection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import ConnectionPool

from app.config import settings


def create_pool() -> ConnectionPool:
    return ConnectionPool(
        settings.database_url,
        min_size=1,
        max_size=5,
        timeout=5,  # 5 秒拿不到連線就放棄，main.py 會回 503
        open=False,  # 由 main.py 的 lifespan 打開
        kwargs={
            "row_factory": dict_row,  # 每一列讀成 dict，而不是 tuple
            "options": "-c search_path=potion",  # 資料表都在 potion 這個 schema
        },
    )


pool = create_pool()


def get_conn() -> Iterator[Connection[DictRow]]:
    """借一條連線給 API。yield 之後的收尾由 with 負責：成功就 commit，出錯就 rollback，再還回連線池。"""
    with pool.connection() as conn:
        yield conn


# API 的參數寫 conn: Conn，FastAPI 就會先執行 get_conn()，再把連線傳進來（依賴注入）。
Conn = Annotated[Connection[DictRow], Depends(get_conn)]
