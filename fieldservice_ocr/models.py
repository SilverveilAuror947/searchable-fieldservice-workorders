from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class WorkOrder:
    work_order_id: str
    dispatch_status: str
    technician_id: str
    follow_up: str


@dataclass(frozen=True)
class SearchHit:
    text: str
    metadata: dict[str, Any]


@dataclass(frozen=True)
class IndexedWorkOrder:
    work_order: WorkOrder
    text: str
    matches: list[SearchHit]
