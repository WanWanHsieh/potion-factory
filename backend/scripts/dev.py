"""開發時用這個啟動網站：python scripts/dev.py，存檔後會自動重新載入。

為什麼不直接用 uvicorn --reload：在 Windows 上，它靠送出 Ctrl+C 關掉舊程式，
但訊號有時送不到，網站就會一直執行舊版，看起來像存檔沒有用。
這裡改成直接結束舊程式，再啟動新的。
"""

import os
import sys
from pathlib import Path

from uvicorn import Config, Server
from uvicorn._subprocess import get_subprocess
from uvicorn.supervisors.statreload import StatReload

BACKEND_DIR = Path(__file__).resolve().parent.parent
PORT = 8020


class Reloader(StatReload):
    def restart(self) -> None:
        self.mtimes = {}  # 忘記舊的存檔時間，重新開始記
        self.process.terminate()
        self.process.join()
        self.process = get_subprocess(config=self.config, target=self.target, sockets=self.sockets)
        self.process.start()


# Windows 會把這個檔案重新載入一次來啟動子程式，所以一定要有這個判斷，否則會一直重複啟動
if __name__ == "__main__":
    os.chdir(BACKEND_DIR)
    sys.path.insert(0, str(BACKEND_DIR))  # 讓 Python 找得到 app 資料夾
    config = Config("app.main:app", port=PORT, reload=True, reload_dirs=["app"])
    Reloader(config, target=Server(config).run, sockets=[config.bind_socket()]).run()
