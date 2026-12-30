"""所有 API 的輸入與輸出格式。FastAPI 靠這些模型檢查輸入、整理輸出，並產生 /docs 文件。

數量欄位宣告成 float：PostgreSQL 的 numeric 讀進來是 Decimal，不轉的話 JSON 會變成字串。
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# Literal 代表只能是這幾個值，其他值會被擋下來回 422。
WorkOrderStatus = Literal["planned", "brewing", "on_hold", "completed", "exploded"]
Cauldron = Literal["C1", "C2", "C3"]


# ---- 1. 熬製單清單 ----
class WorkOrderFilter(BaseModel):
    """GET /work-orders 的查詢參數。"""

    model_config = ConfigDict(extra="forbid")  # 參數名稱打錯時回 422，不會默默忽略

    status: WorkOrderStatus | None = None
    cauldron: Cauldron | None = None
    due_from: date | None = None
    due_to: date | None = None
    overdue: bool = False
    as_of: date = Field(default_factory=date.today, description="用哪一天判斷延誤")
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)


class WorkOrderItem(BaseModel):
    wo_no: str
    potion_name: str
    cauldron: Cauldron
    status: WorkOrderStatus
    planned_qty: int
    due_date: date
    days_overdue: int


class WorkOrderList(BaseModel):
    total: int
    items: list[WorkOrderItem]


# ---- 2. 單一熬製單 ----
class LotUsage(BaseModel):
    lot_no: str
    qty: float


class MaterialCheck(BaseModel):
    ingredient_code: str
    ingredient_name: str
    unit: str
    required_qty: float
    issued_qty: float
    result: Literal["ok", "short", "over", "unplanned"]
    lots: list[LotUsage]


class PotionLot(BaseModel):
    lot_no: str
    qty: int
    shipped_to: str | None  # None 代表還在倉庫


class WorkOrderDetail(BaseModel):
    wo_no: str
    potion_name: str
    cauldron: Cauldron
    status: WorkOrderStatus
    planned_qty: int
    due_date: date
    note: str | None
    materials: list[MaterialCheck]
    potion_lots: list[PotionLot]


# ---- 3. 材料批號追溯 ----
class TraceSummary(BaseModel):
    used_qty: float
    work_order_count: int
    bottles_total: int
    bottles_shipped: int
    bottles_in_stock: int


class TraceWorkOrder(BaseModel):
    wo_no: str
    potion_name: str
    status: WorkOrderStatus
    used_qty: float
    potion_lots: list[PotionLot]


class LotTrace(BaseModel):
    lot_no: str
    ingredient_name: str
    supplier: str
    status: Literal["released", "quarantined"]
    summary: TraceSummary
    work_orders: list[TraceWorkOrder]


# ---- 4. 關卡判定 ----
class CaseAnswer(BaseModel):
    quarantine_lot: str
    potion_lots: list[str] = []
    stop_work_orders: list[str] = []


class RecallSummary(BaseModel):
    bottles_total: int
    bottles_shipped: int
    bottles_in_stock: int


class CaseResult(BaseModel):
    result: Literal["perfect", "missed", "excess"]
    missed_count: int
    extra_count: int
    summary: RecallSummary | None = None  # 只有 perfect 才給，避免洩漏答案


# ---- 5. 咒語書精靈 ----
class SpiritQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=200)


class SpiritAnswer(BaseModel):
    answer: str
    source: str | None  # None 代表咒語書查不到

class StockItem(BaseModel):
    lot_no: str
    ingredient_name: str
    unit: str
    qty_received: float
    used_qty: float
    remaining_qty: float


# ---- 6. 第 2、3 關 ----
class PlanMaterial(BaseModel):
    ingredient_name: str
    unit: str
    need_qty: float  # 還需要投多少（已經投過的不算）
    stock_qty: float  # 倉庫裡還能用多少


class WaitingOrder(BaseModel):
    wo_no: str
    potion_name: str
    planned_qty: int
    due_date: date
    materials: list[PlanMaterial]


class MixupAnswer(BaseModel):
    """第 2 關的答案，填材料代碼。"""

    missing: str  # 忘了投的
    wrong: str  # 不該投卻投了的


class PlanningAnswer(BaseModel):
    """第 3 關的答案，填熬製單號。"""

    shortage_wo: str  # 缺料的
    first_wo: str  # 要先做的


class Lesson(BaseModel):
    reason: str  # 為什麼是這個答案
    mes: str  # 對應的 MES 觀念
    interview: str  # 面試時可以怎麼講


class LevelResult(BaseModel):
    correct: bool
    feedback: list[str]  # 每個判斷各一句
    lesson: Lesson | None = None  # 全對才給，避免洩漏答案


class Hint(BaseModel):
    step: int
    total: int
    text: str

class LotStatusUpdate(BaseModel):
    status: Literal["released", "quarantined"]
