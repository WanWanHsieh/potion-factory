# 魔法藥水工廠

用魔法藥水模擬 MES 的工單、投料比對與批號追溯，並做成三關小遊戲：追查事故（批號追溯）、爆炸的大釜（投料防錯）、今天先做哪一張（缺料檢查與排程）。所有資料都是虛構的。

技術：FastAPI、PostgreSQL（psycopg 3）、Vue 3（TypeScript）、pytest

## 啟動（Windows PowerShell）

需要 Python 3.11 以上，以及 Docker Desktop 或自己的 PostgreSQL。

```powershell
# 1. 啟動資料庫（在專案根目錄）
docker compose up -d

# 2. 安裝套件並匯入假資料（在 backend 目錄）
cd backend
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python scripts/init_db.py

# 3. 啟動網站
.\.venv\Scripts\python scripts/dev.py
```

- 遊戲：http://127.0.0.1:8020
- API 文件：http://127.0.0.1:8020/docs

不用 Docker 時，先建立一個空的資料庫，把 `backend/.env.example` 複製成 `backend/.env`，再改成自己的連線字串。
`init_db.py` 會清空並重建那個資料庫裡的 `potion` schema，不會動到其他 schema。

## 測試（在 backend 目錄）

```powershell
.\.venv\Scripts\python -m pytest                        # 主要功能
.\.venv\Scripts\python -m pytest exercises/test_ex1.py  # 第 1 題練習
```

## 修改前端

需要 Node.js 22.12 以上。後端保持執行，另外開一個視窗：

```powershell
cd frontend
npm install
npm run dev      # 打開 http://localhost:5173，存檔就會更新
npm run typecheck  # 檢查型別有沒有寫錯
npm run build    # 改完後重新產生 dist，8020 的遊戲才會更新
```
