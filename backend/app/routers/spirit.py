"""咒語書精靈。目前只是比對關鍵字，還沒有用到 AI。

第 2 週換成 RAG、第 4 週換成 Agent 時，要守住三個規則：
附上出處、查不到就說不知道、只給線索而不直接說出元凶。
"""

from fastapi import APIRouter

from app.schemas import SpiritAnswer, SpiritQuestion
from app.spellbook import SPELLBOOK

router = APIRouter(prefix="/spirit")


@router.post("/ask", tags=["2. 遊戲"], summary="問咒語書精靈")
def ask_spirit(body: SpiritQuestion) -> SpiritAnswer:
    for keywords, answer, source in SPELLBOOK:
        if any(word in body.question for word in keywords):
            return SpiritAnswer(answer=answer, source=source)
    return SpiritAnswer(answer="我翻遍咒語書也沒找到，所以我不知道。換個問法試試看？", source=None)
