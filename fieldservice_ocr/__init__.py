"""OCR and retrieval workflow for field-service work orders."""

from .service import index_work_order, search_work_orders

__all__ = ["index_work_order", "search_work_orders"]
