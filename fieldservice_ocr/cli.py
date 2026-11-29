import argparse
import json

from openai import OpenAI

from .client import InfraiClient
from .models import WorkOrder
from .service import index_work_order, search_work_orders


def main() -> None:
    parser = argparse.ArgumentParser(description="Index a field-service work-order scan.")
    parser.add_argument("pdf_path")
    parser.add_argument("--collection", default="work-orders")
    parser.add_argument("--work-order-id", default="WO-1001")
    parser.add_argument("--technician-id", default="tech-17")
    args = parser.parse_args()
    client = InfraiClient()
    openai_client = OpenAI(api_key=client.api_key, base_url="https://api.infrai.cc/v1")

    def embed(value: str) -> list[float]:
        result = openai_client.embeddings.create(model="text-embedding-3-small", input=value)
        return list(result.data[0].embedding)

    work_order = WorkOrder(args.work_order_id, "dispatched", args.technician_id, "Confirm compressor serial number.")
    indexed = index_work_order(client, open(args.pdf_path, "rb").read(), work_order, embed, args.collection)
    matches = search_work_orders(client, "technician follow-up for dispatched compressor", embed, args.collection)
    print(json.dumps({"text": indexed.text, "dispatch_status": work_order.dispatch_status, "matches": [hit.metadata for hit in matches]}, indent=2))


if __name__ == "__main__":
    main()
