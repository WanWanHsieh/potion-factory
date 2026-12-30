"""程式的入口。uvicorn app.main:app 就是執行這個檔案裡的 app。"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from psycopg import OperationalError
from psycopg_pool import PoolTimeout

from app import db
from app.routers import exercises, game, levels, lots, spirit, work_orders


@asynccontextmanager
async def lifespan(app: FastAPI):
    """yield 之前在啟動時執行，yield 之後在關閉時執行。"""
    db.pool = db.create_pool()  # 連線池關掉後不能重開，所以每次啟動都建新的
    db.pool.open()  # 不等待連線成功，所以資料庫沒開時網站仍能啟動
    yield
    db.pool.close()


app = FastAPI(title="魔法藥水工廠", lifespan=lifespan)


# 任何一支 API 連不到資料庫時，都統一回 503 和看得懂的訊息，不必每支各寫一次。
@app.exception_handler(PoolTimeout)
@app.exception_handler(OperationalError)
def database_unavailable(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "連不到資料庫，請確認資料庫已啟動"})


@app.get("/health", tags=["0. 健康檢查"], summary="確認資料庫連得到")
def health(conn: db.Conn) -> dict[str, str | int]:
    row = conn.execute("SELECT count(*) AS n FROM work_orders").fetchone()
    return {"status": "ok", "work_orders": row["n"]}


# 每個檔案管一類 API，在這裡集合起來。
app.include_router(work_orders.router)
app.include_router(lots.router)
# levels 要放在 game 前面：/cases/2/answer 也符合 game 的 /cases/{case_id}/answer，先登記的先用。
app.include_router(levels.router)
app.include_router(game.router)
app.include_router(spirit.router)
app.include_router(exercises.router)

# 遊戲畫面。一定要放在最後，否則會蓋掉上面的 API。
DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="game")
