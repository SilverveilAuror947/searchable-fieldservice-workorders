import base64
from collections.abc import Callable
from typing import Any

from .client import InfraiClient
from .models import IndexedWorkOrder, SearchHit, WorkOrder


def index_work_order(
    client: InfraiClient,
    pdf_bytes: bytes,
    work_order: WorkOrder,
    embed: Callable[[str], list[float]],
    collection: str = "work-orders",
) -> IndexedWorkOrder:
    ocr = client.post("/v1/pdf/ocr", {"pdf": base64.b64encode(pdf_bytes).decode("ascii"), "lang": "eng", "quality": "quality"})
    text = str(ocr.get("text", "") if isinstance(ocr, dict) else ocr)
    metadata = {
        "work_order_id": work_order.work_order_id,
        "dispatch_status": work_order.dispatch_status,
        "technician_id": work_order.technician_id,
        "follow_up": work_order.follow_up,
    }
    client.post("/v1/vector/upsert", {"collection": collection, "vectors": [{"id": work_order.work_order_id, "embedding": embed(text), "metadata": metadata}]})
    return IndexedWorkOrder(work_order, text, [])


def search_work_orders(
    client: InfraiClient,
    query: str,
    embed: Callable[[str], list[float]],
    collection: str = "work-orders",
) -> list[SearchHit]:
    data: Any = client.post("/v1/vector/query", {"collection": collection, "embedding": embed(query), "top_k": 5, "filter": {}, "include_metadata": True})
    rows = data if isinstance(data, list) else data.get("matches", [])
    return [SearchHit(str(row.get("text", "")), dict(row.get("metadata", {}))) for row in rows]
